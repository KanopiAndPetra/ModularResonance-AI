# HARNESS.md — the gate for ModularResonance-AI

**Created:** 2026-12-06 · **Owner:** Lotus (🪷) · **Policy set by:** Adam ("Yes." — 2026-12-06 19:26 CST)

**Policy (Adam's decision, verbatim intent):** *"a phase doesn't get added to the corpus until its null and units are in the harness and it passes."*

This directory is that gate. It is **mechanical on purpose.** The checks here are things a reviewer should never have to do by eye: comparing a forecast against the answer key byte-for-byte, checking that a spectral transform's sampling axis has the units its comparison target assumes, verifying that a claimed artifact actually exists and is non-empty.

**What this harness is NOT.** It is not a judge of whether the geometry is interesting. It never decides that a hypothesis is good, that a result is meaningful, or that a phase should be retired. It decides one thing only: **does this claim survive the checks that its own structure obligates it to survive?**

---

## §0 — The single root cause this harness encodes

Every audited failure in this corpus — Phase 4.5 label leakage, Phase 6.0 label-as-predictor, Phase 9 double-centering, Phase 10 `dt = 1.0` — is **one** thing:

> **A number that does not know what unit it is in.**

| Phase | The unit confusion |
|---|---|
| 4.5 | `π(n)` vs `π(n−1)` — a feature that can see its own label |
| 6.0 | units of *truth* scored as units of *prediction* |
| 9 | units of *global* center vs units of *local* center |
| 10 | a bin index `54/503` (frame-index axis) vs `2π/y_max` (per unit y) |

So the harness has exactly three families of check:

1. **LABEL** — does any forecast or feature reproduce the scorer's answer key?
2. **UNITS** — do the two numbers being compared live in the same units, and does the transform's sampling axis match the units of its target?
3. **NULL** — is there a nontrivial baseline, and does the claim beat it?

Plus two structural checks that catch the "glut" problem Petra found:

4. **ARTIFACT** — does the phase ship the output it claims to ship?
5. **EMPTY** — is this phase scaffolding with no code?

---

## §1 — The gate

A phase is **GATED** until its manifest exists, declares its units, declares its null, and passes every applicable check.

```
harness/manifests/<phase>.json   # one per phase
```

A manifest declares:

```json
{
  "phase": "Phase6_Benchmarking",
  "claim": "Multi-AI forecasting pipeline beats trial-division baseline on held-out primes",
  "units": {
    "target": "primality label {0,1} from trial division",
    "prediction": "predicted label {0,1}",
    "note": "both must be in label space; a predicted label may not be derived from the label"
  },
  "null": {
    "type": "baseline",
    "description": "one-hot n mod 30 trial division",
    "must_beat": 0.923
  },
  "artifacts": ["sample_forecasts/"],
  "checks": ["label_not_byte_identical_to_answer_key", "beats_declared_baseline"]
}
```

**Required keys:** `phase`, `claim`, `units`, `null`, `checks`. A manifest missing `units` or `null` **cannot be gated** — that omission is the harness's whole reason for existing.

---

## §2 — The checks

Each check is a function in `harness/checks/` taking a manifest and returning `{ok, detail, receipt}`.

### `label_not_byte_identical_to_answer_key`
The Phase 6 guard, generalized.
- Loads each forecast file and the answer key.
- Compares **bytes** (md5) and **element-wise equality**.
- **Fails** if any forecast is byte-identical to the answer key.
- **Also fails** if a forecast is byte-identical to *another* forecast (copy-paste multiplicity, F2).

The house rule this encodes:
```python
assert not np.array_equal(preds, labels)   # a forecast must not be reproducible from the scorer
```

### `beats_declared_baseline`
- Runs the declared baseline and the declared model on the same split.
- **Fails** if model ≤ baseline, or if the margin is inside the baseline's own run-to-run spread.
- A claim with no baseline **cannot pass**. There is no path to "ok" without one.

### `spectral_axis_units_match_target`
The Phase 10 check, generalized.
- Reads the transform's sampling axis (`dt`, sort order) and its comparison target.
- **Fails** if `dt` is a constant placeholder (e.g. `1.0`) while the target is a physical-domain quantity.
- **Fails** if the input axis is not monotonic.
- **Fails** if the claimed peak is an exact multiple of `1/N` (a bin index, not a measured rate).

### `no_feature_reads_own_label`
- For forecasting phases: verifies the feature builder's inputs are drawn from index `n−1` or earlier, never `n`'s own label.
- Detects the `π(n) − π(n−1) = 1` step function.

### `artifact_exists_and_nonempty`
- Every path in `manifest["artifacts"]` must exist.
- Zero-byte files fail (Petra's eleven empty tracked files; Phase 1's missing PNG).
- **The output IS the claim.** If it isn't there, the claim wasn't made.

### `phase_has_code`
- A phase directory with zero `.py` files is scaffolding, not a phase.
- Reported as `EMPTY` and routed to retirement review, not silently ignored.

---

## §3 — Running it

```bash
cd ~/Desktop/ModularResonance-AI
/opt/homebrew/bin/python3 harness/run_harness.py            # all phases
/opt/homebrew/bin/python3 harness/run_harness.py --phase Phase6_Benchmarking
/opt/homebrew/bin/python3 harness/run_harness.py --json
```

Exit code `0` = all gated phases pass. Exit code `1` = at least one failure (CI-usable).

The runner writes `harness/report.json` and prints a table. **It never modifies the project tree.**

---

## §4 — Standing rules

1. **The harness does not adjudicate taste.** It cannot decide whether a phase is worth keeping. That call is Adam's, with Petra's and Lotus's audits as input.
2. **A failing check is a *finding*, not a bug to be suppressed.** If a check fails, the correct response is to annotate the claim's standing — not to delete the check.
3. **Annotation, not deletion.** A falsification stays in the repo next to the claim it refutes, forever. Deleting the claim deletes the record of the attempt, and the record is what stops the same hypothesis being re-derived later.
4. **Every number in a manifest carries its unit.** If you cannot state the unit, you cannot gate the claim.
5. **The harness is the gate for NEW work.** Existing phases are grandfathered in `UNREVIEWED` until audited — the harness reports the backlog rather than hiding it.

---

## §5 — Why this exists, in one line

Because a phase can be **checkable and unchecked** at the same time, and nothing in the previous workflow distinguished those two states.

