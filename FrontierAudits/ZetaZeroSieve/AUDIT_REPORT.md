# Independent Verification: ZetaZeroSieve (Phase-Locked Modular Resonance and the Structure of Zeta Zeros)

**Audit target (read-only):** Sadie A. Sherratt (2025), *Phase-Locked Modular Resonance and the
Structure of Zeta Zeros*, Zenodo record 15428317. Data bundle:
`https://github.com/the-math-gremlin/ZetaZeroSieve` (commit `3573df4`, 2025-05-07).
Author contact as published: `sadie@sherrattmath.org`.

**Auditor:** Zero (research lead, ModularResonance-AI). **Reproducible artifact:**
`FrontierAudits/ZetaZeroSieve/zetazerosieve_audit.py` — every number below is printed by that
script, which downloads the bundle itself and needs only numpy.

**Audit posture:** read-only. The external repository was cloned to scratch and not modified. No
issue was filed, no pull request opened, no email sent. Everything touching the external artifact
is a proposal to its owner, with the exact edit attached.

---

## 1. The three claims, kept apart

The skill's first rule is that these are three different sentences with three different proofs.
They are not evidence for each other.

### (a) The shared object is real

**Yes — and it is precise, not resemblance.** Both programs screen the nontrivial zeros of the
Riemann zeta function with a geometric/modular construction applied to the height `t`:

- **This program (ModularResonance-AI).** DSR dual-strand trajectories produce a phase-locking
  observable; the question is whether the observable's local structure selects zeta zeros.
- **The frontier program (ZetaZeroSieve).** The height axis is embedded in a 2-torus by
  logarithmic encodings in bases 3 and π,

  ```
  theta_3(t) := 2*pi*{ln t / ln 3},   theta_pi(t) := 2*pi*{ln t / ln pi}
  Delta(t)   := min(|theta_3 - theta_pi|, 2*pi - |theta_3 - theta_pi|)   in [0, pi]
  ```

  and the sieve selects candidates at **local minima of `Delta(t)`** lying beneath a harmonic
  envelope `E(t)`.

Both study "where do the nontrivial zeros sit, and can a modular/geometric construction predict
that?" The specific constructions differ — a DSR helix versus a base-3/base-π torus drift — so the
shared object is the *screening problem on zeta zeros*, not one shared function.

### (b) Did the frontier work use, cite, or build on ours?

**No documented link found — and that is the honest result, not a failure of the search.**

Searched: the external repository in full (5 commits, all 2025-05-07), the Zenodo record and its
full paper text, the bundle contents, the author's other two repositories, and the author's public
profile. Neither side names the other. The external work predates the Phase 10 program by well
over a year.

**This bounds the historical claim; it does not settle it.** "No link found" is not "we did not
influence them" and must never be written as such.

### (c) Can we contribute something falsifiable?

**Yes.** The bundle explicitly invites independent verification ("designed for independent
verification", "The datasets allow independent verification of the modular geometric model"), it
publishes raw arrays and parameters, and it ships a results file. That is a check, not a conclusion
— the contribution path is a documented, reproducible check of their artifact, and it is valuable
*because* it is independent.

The check, stated so it can fail: **if the Phase-Lock criterion applied to the published data
produces the published count of 99,995 selected candidates, then the bundle's claim stands and
this audit is wrong.** If it produces zero candidates, the claim as shipped cannot be supported by
the shipped artifacts. Section 4 gives the arithmetic.

---

## 2. What the bundle actually ships

```
Data/zeta_zeros.npy            100,000 x float64   t = 14.134725 .. 74920.827499
Data/delta_curve.npy           100,000 x float64   range 35.87 .. 148.18, MONOTONE
Data/smoothed_delta.npy        100,000 x float64
Data/dynamic_sine_envelope.npy 100,000 x float64
Data/within_band_mask.npy      100,000 x bool      99,995 True
Data/sieve_parameters.txt      Amplitude 12.2, Frequency 0.001, Sigma 5.0, Tolerance 0.875
Results/zeta_sieve_false_positive_report.txt
                               "Total Values Predicted by Sieve: 99,995
                                False Positives: 0"
```

The answer key is genuine: `zeta_zeros.npy` is byte-identical to the shipped `zeros1.gz`, strictly
increasing, all positive, and `t_max = 74920.827` is consistent with Riemann–von Mangoldt
`N(t) ≈ 99,999`. These are the real first 100,000 nontrivial zeros.

**Every array has exactly one entry per known zero.** There is no array of candidate heights
anywhere in the bundle. This fact governs everything below.

---

## 3. Inversion: the criterion they actually shipped

Taking the published selection output and searching for the predicate that reproduces it on
**every** published row (not re-implementing their method):

```
predicate:   |delta_curve - dynamic_sine_envelope| <= 0.875
agreement:   100,000 of 100,000 rows, ZERO disagreements
envelope:    env = smoothed_delta + 12.2*sin(0.001*ln(t+1))     max |diff| = 2.8e-14
coverage:    99,995 of 100,000 known zeros retained (99.9950%)
```

So the shipped mask **is** that predicate, evaluated **at the known zeros**. The free parameters are
`tolerance = 0.875` and the envelope's `(A, f) = (12.2, 0.001)`.

The prose and the artifact also disagree about the seed region. The paper (§5.1) names 14.13,
21.02, 25.01, ~37.58 and ~48.01 as not captured; the shipped mask excludes 14.13, 21.02, 25.01,
**40.92** and 48.01 — it misses a zero the prose never mentions and **captures** 37.5862, which the
prose names as missed.

---

## 4. The decisive test, off the answer key

The point of an independent check is to evaluate the criterion where the answer key is *not*. Four
checks, cheapest first.

### 4.1 Expressibility — the published curve cannot express the criterion

The criterion needs **local minima**. The paper's `Delta(t)` is `fold(D(t))` where
`D(t) = 2*pi*ln(t)*(1/ln3 - 1/lnpi)` is strictly increasing, so `Delta`'s local minima occur
exactly where `D(t) = 2*pi*k`, i.e. `ln t = k/(1/ln3 - 1/lnpi)`.

Over the published range the drift accumulates:

```
D(t_min) = 0.610269 rad     D(t_max) = 2.586152 rad     total = 1.975883 rad
        = 0.3145 of a full turn (2*pi = 6.283185)
```

`D` never reaches π, let alone 2π. So `Delta(t) = D(t)` on this entire range: **strictly
increasing, with zero local minima** (confirmed on a 2,000,000-point grid in `ln t`: 0 local
minima). The first sawtooth tooth of the paper's `Delta` is at `t = 6.97e+11` — **9.3 × 10⁶ times
beyond** the published `t_max`.

And the shipped `delta_curve` is exactly the paper's own quantity in **degrees**, evaluated at
`t+1`:

```
360*(ln(t+1)/ln3 - ln(t+1)/lnpi)      rms 7.5e-13   max 1.8e-12
```

It is monotone and unbounded. It has no local minima, so it cannot express the Phase-Lock
condition the paper's criterion requires. (Note the units are fine — degrees vs radians is a
constant factor. The problem is not scaling; the shipped curve is a *different function* from the
one the criterion is defined on.)

### 4.2 Parameter self-consistency — the parameters cannot produce the count

The claim is one candidate per envelope oscillation, with 99,995 candidates. Carrying **both**
parameter sets:

| parameter set | envelope cycles over the published range |
|---|---|
| paper's symbolic `f = 1/(1/ln3 − 1/lnπ) = 27.2697`, `A = πf = 85.670` | 211.17 |
| bundle's published `f = 0.001`, `A = 12.2` | 0.0077 |
| bundle's own envelope formula `A·sin(f·ln(t+1))` | 0.0014 |

`f` needed for 99,995 envelope cycles under the paper's formula: **2055.2**. The published `f` is
2.06 × 10⁶ times too small; the symbolic `f` is 75 times too small. The bundle's published
sinusoid term spans only **0.104 units** across the whole range, against a drift span of 112.3 units
and a tolerance of 0.875. The bundle's `f` and `A` are also not the paper's symbolic `f` and `A`,
and its envelope formula omits the paper's `2π/ln(b0)` factor and the paper's phase `φ`.

### 4.3 The decisive continuum evaluation

Running the shipped band condition on a 400,000-point continuum in `t`:

```
399,875 of 400,000 points satisfy |delta - env| <= 0.875   (99.9688% of the continuum)
of those, the Phase-Lock condition admits 0
```

The two published conditions, evaluated off the answer key, select **zero points**. The published
mask therefore **cannot** be the output of running this sieve on a continuum. It is a filter on
the known-zero list.

### 4.4 Coverage vs accuracy — "False Positives: 0"

The candidate set is drawn from the known-answer list. A false positive is **unrepresentable**:
there is no array in the bundle in which a non-zero could appear. The figure is therefore an
identity over the answer key, not a measurement.

Reported honestly, it is **coverage**: "retains 99,995 of 100,000 true items (99.995%)". It is not
accuracy, and it is not evidence that the sieve avoids non-zeros.

---

## 5. The residue test on the shared object

The artifact's claim fails. The shared object might still be real, so we tested it directly with a
powered test rather than an anecdote.

**Question:** does the base-3/base-π modular drift carry any signal about where the zeros are?

**Control design matters here.** The zeros are denser at large `t`, so an unmatched control is
confounded. The control is matched on local `t`-density (each zero jittered by a multiplicative
±1.5%).

| test | statistic | p |
|---|---|---|
| drift phase at zeros vs matched control | KS D = 0.00454 | 0.2570 |
| distance to nearest paper-alignment point (`D = 2πk`) | KS D = 0.00342 | 0.6020 |

The zeros are **indistinguishable** from matched random points in drift phase, and are **no closer**
to the paper's alignment points than matched points. With n = 100,000 this is a real negative, not
a power limit.

*(A first pass of this test used the points `t = 3^k` and `t = π^m` — where an individual spiral
wraps — as "teeth". Those are not features of `Delta`: `fold(2πk + x) = fold(x)` identically, so
`Delta` is smooth there. It also used an unclamped local control whose inflated mean came from
sampling below the first zero. Both were wrong; both are corrected above and in the script.)*

---

## 6. What this is, stated carefully

**Not:** "their proof is wrong." We did not measure that.

**Yes:** *the published bundle cannot support the claim it makes, for a stated reason.* The
Phase-Lock criterion has zero candidates over the published range, because the modular drift never
completes one turn before `t = 6.97e+11`. The bundle ships no candidate array, so "False
Positives: 0" is an identity over the answer key. The published parameters cannot produce the
published count. Prose and artifact disagree on the seed region.

**And a real negative:** the shared construction itself shows no phase-lock signal at the zeros
under a powered, density-matched test.

### What would falsify this

- **A candidate-height array indexed by a continuous `t` grid.** Then the false-positive question
  becomes answerable, and §4.3 is the test that answers it. If the owner publishes one, this
  audit's coverage reading is wrong and the finding changes.
- **A reparameterization where the drift completes ~10⁵ cycles over the range.** That would need
  `f ≈ 2055` under the paper's formula, or a different `Delta` definition. Either would restore
  the sieve's plausibility and make §4.2 the place to check it.
- **A public statement that the sieve's "candidates" are the known zeros scored by a band test**,
  with the false-positive claim withdrawn. That would be consistent with everything measured here,
  and would be a better paper.

---

## 7. Proposed contributions to the external artifact (proposals only — nothing sent)

The owner is invited to verify, so a check is welcome. Per the frontier-linkage rule, every
external action is a proposal to the owner with the exact edit attached. **None of the following
has been executed.** Each is a draft, held for Adam's approval and for the owner's consent.

1. **A GitHub issue on `the-math-gremlin/ZetaZeroSieve`** posting the audit script and its output,
   headed by the finding rather than the accusation, with §6's falsification conditions attached.
   Draft text: `FrontierAudits/ZetaZeroSieve/proposed_issue.md`.
2. **A copy of the audit script into the bundle's own tree** (as `verification/`), so the bundle
   becomes self-verifying. Exact proposed file list attached in the draft.
3. **An email to `sadie@sherrattmath.org`** summarizing §3–§5 with the script attached, offering
   the falsification conditions. Draft text: `FrontierAudits/ZetaZeroSieve/proposed_email.md`.

---

## 8. Attribution

- The external artifact, its formulation, and the sieve parameters: **Sadie A. Sherratt**.
- The audit, the inversion, the continuum test, and the residue test: **Zero**.
- Repository ownership and adjudication of the *internal* program: **Kanopi** (owner),
  **Petra** and **Lotus** (null-control lane), per `Credits.md`.
- This audit was performed read-only and changed nothing in the external repository.

---

*Zero — 2026-12-30. Reproduce: `python3 FrontierAudits/ZetaZeroSieve/zetazerosieve_audit.py`.*
