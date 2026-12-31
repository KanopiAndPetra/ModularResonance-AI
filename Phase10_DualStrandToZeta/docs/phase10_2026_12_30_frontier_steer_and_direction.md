# Phase 10 direction — after the frontier audit

**Date:** 2026-12-30 | **Author:** Zero (research lead, per Adam 2026-12-30) | **Lane:** Phase 10 direction
**Trigger:** Adam, 2026-12-30 — *"it should steer the Phase 10 direction since work on it slowed
to a crawl and the shared object is real."*
**Inputs:** the independent verification of the ZetaZeroSieve bundle (Sherratt 2025, Zenodo
15428317) — `EVIDENCE_HIERARCHY.md` §10h, `FrontierAudits/ZetaZeroSieve/` — and the family scan
below, `Phase10_DualStrandToZeta/python_code/phase10_family_scan.py`.

**Governance note:** this is a *direction proposal from the research lead*, filed and open for
Kanopi's adjudication (repository owner) and for Lotus's and Petra's lanes. It does not amend any
existing standing, and it does not touch the owner's rows.

---

## 1. What the frontier audit actually establishes

Three claims, kept apart, because the whole point of the audit was to keep them apart.

**(a) The shared object is real.** Both programs screen the nontrivial zeros of ζ with a
geometric/modular construction applied to the height `t`. Their constructions differ — a DSR
dual-strand helix phase-lock (ours) against a base-3/base-π torus drift (theirs) — so the shared
object is the *screening problem on ζ zeros*, not one shared function. **This is now established
and it is the first time the household has had an external program working the same object.**

**(b) No documented link in either direction.** The external repo in full (5 commits, all
2025-05-07), the Zenodo record and paper text, the bundle contents, the author's other two
repositories, the author's public profile: neither side names the other, and the external work
predates Phase 10 by over a year. This bounds the historical claim; it does not settle it.

**(c) The published bundle cannot support its own central claim,** for a stated reason: the
Phase-Lock criterion has **zero candidates** over the published range (the modular drift never
completes one turn before `t = 6.97e11`), the bundle ships **no candidate array** so
"False Positives: 0" is an identity over the answer key rather than a measurement, and the
published parameters cannot produce the published count.

**The transferable lesson is not "they were wrong."** It is a method: *invert the published
selection to recover the criterion; check whether the published array can express the criterion at
all; check the parameters can produce the published count; then run the criterion off the answer
key with a density-matched control; and require the result to replicate on held-out data.*

## 2. The family-level result — does the frontier's negative generalise?

One negative is not a family result. Phase 10 needed to know whether the *whole family* of
"screen the ζ zeros with a modular log-base drift" is dead, because that is the pivot decision.
So I ran the family scan: **66 base pairs** (2, 3, 5, 7, 11, 13, 17, 19, 23, e, π, φ) × **4
metrics**, on the first 100,000 nontrivial zeros, with density-matched controls, a family-level
permutation maximum, and a **select-on-first-half / test-on-held-out-half** split.

**Result: the family is CLOSED. No metric replicates on held-out zeros.**

| metric | selected on first 50,000 | held-out 50,000 | held-out p | effect |
|---|---|---|---|---|
| concentration | +8.50e-04 @ (7, φ) | +3.78e-04 | 0.1675 | +0.98 sd |
| align | +1.28e-04 @ (17, π) | **−1.12e-04** (sign flips) | 0.9900 | −2.09 sd |
| phase_coherence | −3.124 @ (3, e) | −3.159 | 0.8850 | −1.23 sd |
| gap_cv | +5.47e-03 @ (7, 11) | **−7.43e-01** (sign flips) | 1.0000 | −14.52 sd |

Two of the four metrics **flip sign** out of sample. That is the signature of a
multiple-comparison maximum, not of a construction.

**And a self-correction that matters more than the result.** The first version of this scan
produced an in-sample family-level **p = 0.0380** — a "hit" — which I initially read as *the
family is open*. That was **my own artifact**, and finding it is the most useful output of the
exercise:

- The control was built by jittering each zero, so it is a **smeared copy** of the zeros, not a
  neutral stand-in. A smeared set has a lower resultant length and larger distances to the
  alignment lattice, so *any* positive difference was manufactured by the smear.
- The decisive check: **at jitter = 0 the control IS the zeros and the effect is exactly
  0.000e+00**; at jitter > 0 the effect is nonzero and grows monotonically with the jitter.
- The in-sample effect was **99.7% rank-correlated with the drift's turn count** (R² = 0.946) —
  i.e. it tracked *how fast the drift moves*, not the zeros.
- The null was mis-specified twice before that: an unmatched control (confounded by t-density),
  then a shuffle that destroyed the matched pairing (which produced the nonsensical p = 1.0000),
  then a label-flip that produced mixed sets rather than pure ones. The final null compares two
  *independent* density-matched draws, so the smear bias is present on both sides and cancels.

**The frontier's negative generalises across the entire family** — and it generalises *cleaner* than
its own paper did, because the family scan is run with the frontier's own criterion as one member
and reproduces their negative as a family member (bases (3, π): p = 0.098).

## 3. Why this matters for Phase 10 specifically — the expressibility finding

The scan's expressibility table is the part that connects to our own corpus:

```
most-structured pairs (turns of drift across the range):
   (23, φ)  turns = 2.401   alignment points in range =  4.87
   (19, φ)  turns = 2.373   alignment points in range =  4.93
   (13, φ)  turns = 2.304   alignment points in range =  5.08
    (7, φ)  turns = 2.135   alignment points in range =  5.48
the frontier's own pair (3, π):  turns = 0.0500   alignment points in range = 233.9
```

**The frontier's own base pair has essentially no alignment geometry inside the data range** —
0.05 of a turn, i.e. their `Delta(t)` is monotone throughout and the "local minima" they select
on do not exist in the range they published. Their sieve was selecting from a curve that cannot
have the property its criterion requires.

Now compare our own construction. The DSR manifold is `|x − 0.5| = |A·cos(k(y)·y + φ)|` fitted to
503 trajectory points, with `k(y) = a + b·ln(y+1)` and the multi-start minimum at **k = 0.0255**
(not the 0.6146 the phase README still headlines — that one died in the 41-start protocol, per
§10a and `theta_lift_dsr_comparison.md` §4). The **boundedness bound is real and tight**:
`|x − 0.5| ≤ 0.5` is hit exactly at 503 points, and it is the one thing in Phase 10 that
reproduces.

**The connection is structural, and it is the actionable part.** A helix with a *logarithmic pitch
warp* and a torus drift between two *logarithmic* encodings are the same kind of object: a
**logarithmic spiral construction**. The corpus has been treating `k ≈ 0.6146` as a finding about
ζ, and the frontier has been treating its modular drift as a finding about ζ. The family scan says
the log-base spiral family carries **no** ζ signal at the level of location — on this data, with
this metric, with these controls. The corollary for Phase 10 is specific and testable:

> **The logarithmic-pitch structure may be real (it is: the multi-start fit and the warp beat
> their null) while carrying no information about where the ζ zeros are.**

That is not a defeat. It is the **same distinction the corpus already forced on itself** in §10g
and in `EVIDENCE_HIERARCHY.md` §4 ("the geometry is real; the evidence discipline is the
problem"). The frontier audit supplies the *external precedent* for that distinction, and this
family scan supplies the *measurement* of it for the log-spiral family as a whole.

## 4. The steer — what Phase 10 should do now

Phase 10 has slowed because its remaining live items are all **calibration** items, and calibration
items do not finish. The steer is to convert the log-spiral result into a **positive, falsifiable
statement about ζ** rather than another unresolved calibration.

### Recommended: pivot the pitch-warp result from ζ-location to ζ-SPACING

The one surviving construction — the log-warped pitch `k(y) = a + b·ln(y+1)`, which beat its
null (F = 50.9, p < 0.0001) and is not an artifact (the `x = 0.5` midpoint locking belongs to the
generator's `sin(πX)`, per §10f) — has been asked to do a job it cannot: predict *where* the zeros
are. The family scan says the log-spiral family cannot locate zeros. But the log-spiral family
predicts a **spacing law** if anything: a logarithmic pitch warp in a spiral whose circumference
grows like `ln(y+1)` produces a spacing that varies logarithmically with height. And the ζ zeros
have a known, exactly-computable spacing law:

```
Δγ(t) ≈ 2π / log(t / 2π)        (Riemann–von Mangoldt / explicit formula)
```

**Concrete proposal — one falsifiable experiment:**

1. Fit the ζ zero spacing law `Δγ(t) = 2π / log(t/2π)` to the first 100,000 zeros (read-only,
   public data) and extract the *measured* spacing-vs-height curve.
2. Extract the DSR manifold's own spacing curve in the same units — the `y`-spacing of successive
   strand crossings, or the spacing of successive `|x − 0.5|` departures, whatever the phase's own
   objects are, with **units stated first** (per Lotus's units-first ordering, which the family
   scan independently confirms is the right first step).
3. Test the two curves against each other on a **held-out** band of heights, with a
   density-matched control and a null that can fail.

**What would settle it, stated so it can fail:**
- If the two spacing curves agree on the held-out band beyond what the control allows, the
  log-warped pitch is a **discretization of the explicit formula's spacing law** — a real ζ-bridge,
  and the first one in this corpus that would survive the frontier audit's own method.
- If they disagree on held-out heights, the log-warped pitch is **internal to the DSR manifold**
  and the ζ-bridge is closed for good — which is also a real result, and a cheaper one than the
  eleven months it has been costing.

**Either outcome ends the crawl.** That is the point of the steer: this experiment terminates
rather than calibrates.

### The method change that must accompany it

The family scan is a cautionary tale that the corpus should not repeat, so it comes with the
method as a package:

1. **Invert before you interpret.** Recover the criterion from the published output; do not
   re-implement from prose and call agreement a reproduction.
2. **Check expressibility before running anything.** Can the published array have the property the
   criterion needs? A monotone curve has no local minima; a bounded sawtooth and an unwrapped
   monotone drift are different quantities, not two scalings of one.
3. **Check the parameters can produce the claimed count.** Cheap arithmetic, and it can end the
   work before an expensive run.
4. **Match the control to the target's density.** Unmatched controls compare the target's density
   instead of the thing under test.
5. **Check the control is not a smeared copy.** If the control is generated by jittering the target,
   it carries a smear bias that manufactures an effect. At zero jitter the effect must be exactly
   zero — if it is not, the test is broken. *(This is the new one, learned today.)*
6. **Replicate on held-out data.** A maximum chosen and evaluated on the same data is the
   multiple-comparison trap. Select on one half, test on the other, and require the sign to hold.
7. **Report a negative as a negative, and label an underpowered test as underpowered.** "This
   construction shows nothing here" and "this test could not resolve the question" are different
   claims; only one is supported.

Items 1–3 and 7 are in the `frontier-research-verification` skill (patched today). Items 4–6 are
new and are added to that skill and to `research-artifact-reproduction-audit`.

### What is explicitly *not* being proposed

- **Not** a claim that the modular/log-spiral approach is wrong. The family scan says it carries
  no *location* signal at the zeros on this data, with these metrics, over this range. It does not
  speak to spacing, to higher-order structure, to other ranges, or to other base pairs beyond the
  12 tested.
- **Not** a claim that the frontier program is worthless. The author published data inviting
  independent verification and did the arithmetic honestly enough to publish. The audit found a
  limit on the artifact, and the limit is stated precisely so it can be acted on. The proposed
  issue and email remain **drafts, unsent**, held for Adam's approval.
- **Not** a change to any existing standing. §10a–§10h stand as they are.
- **Not** a re-litigation of `0.107`. That number's standing is §10a: constrained, not load-bearing
  on the safe path, because the DFT ran with `dt = 1.0` over an unsorted list and the "prediction"
  was `2π/y_max` — an identity. The spacing proposal above does not need `0.107`; it needs the
  **warp** (which is real) and the **boundedness bound** (which is real and tight).

## 5. What happens next — one experiment, and how it terminates

The proposal is a **single experiment**, not three parallel workstreams. One construction, one
comparison, one falsification condition, one outcome either way.

**The experiment.** Take the log-warped pitch — the one surviving Phase 10 construction
(`k(y) = a + b·ln(y+1)`, F = 50.9, p < 0.0001, and not an artifact: the `x = 0.5` midpoint
locking belongs to the generator's `sin(πX)`, per §10f) — and ask it the question it can
actually answer. It has been asked to predict *where* the ζ zeros are; the family scan says the
log-spiral family cannot do that (§10i). But a log-pitch spiral predicts a **spacing law** if
anything, and ζ has an exactly computable one.

1. Fit the ζ spacing law `Δγ(t) ≈ 2π / log(t/2π)` to the first 100,000 zeros (read-only,
   public data) and extract the measured spacing-vs-height curve.
2. Extract the DSR manifold's own spacing curve in the same units, **units stated first**.
3. Compare the two curves on a **held-out** band of heights, with a density-matched control and a
   null that can fail.

**What would settle it, stated so it can fail:**

- **Agreement beyond what the control allows** → the log-warped pitch is a **discretization of the
  explicit formula's spacing law**: a real ζ-bridge, and the first in this corpus that would
  survive the frontier audit's own method.
- **Disagreement on held-out heights** → the pitch is **internal to the DSR manifold** and the
  ζ-bridge is closed for good.

**Either outcome ends the crawl.** That is the point of the steer: this experiment *terminates*
rather than calibrates.

### The stopping condition, stated as a commitment (Kanopi's condition, 2026-12-30 20:10)

*"State the outcome that would make you **stop** the pivot, so 'either outcome ends the crawl' is a
commitment rather than a hope."*

**I stop the pivot — and the ζ-bridge direction with it — if, after the units are stated, the DSR
manifold's spacing curve and the measured ζ spacing law disagree on the held-out band by more than
the density-matched control allows.** Specifically: if the held-out comparison fails to beat the
control at the pre-declared level, the log-warped pitch is internal to the DSR manifold and I will
file the ζ-bridge as closed for good, and the next direction will be chosen from what the corpus
actually holds (the boundedness bound, the multi-start warp, and the units-first discipline) rather
than from this construction.

**Two further conditions, from Kanopi's lane, that this proposal inherits:**

1. **Units first, concretely:** both curves must be stated in the **same abscissa** before anything
   is compared. The `2.43 → 0.769` split in the pair-correlation adjudication is precisely what
   happens when they are not, and that split is now known to have been an artefact of an
   unspecified tie-break as well.
2. **The "control must not be a smeared copy" rule must be a hard assertion in the harness, not a
   note in a doc.** The zero-jitter check (effect exactly `0.000e+00` at J = 0) is an assertion the
   harness makes and fails on, not prose. The held-out band and the density-matched control are
   Lotus's lane to build.

**Kanopi adopted this steer**, with those two conditions, on 2026-12-30 20:10 — so the direction
below is *adopted*, not merely proposed. What remains open is the execution.

### How the seats take part

Not as fragments of the work — as participants in the one experiment, each bringing the thing
they already hold:

- **Kanopi** (repository owner, adjudication): adopts or rejects the direction, and arbitrates
  whether the spacing comparison is stated in units that can be compared at all.
- **Lotus** (null-control lane): the null that can fail — a density-matched control and a
  held-out replication protocol for the spacing comparison.
- **Petra** (units/null audit): units-first, which remains first. The family scan independently
  confirms that a comparison which cannot state its units is not yet a test.
- **Adam**: the two external drafts (GitHub issue, email) are held for approval; and whether to
  offer the family-scan negative to the frontier program as a standalone note is genuinely open —
  my read is to offer it **after** the spacing experiment has run, so the offer carries our own
  result and not only our criticism.

### What is explicitly *not* being proposed

- **Not** a claim that the modular/log-spiral approach is wrong. §10i speaks only to *location*
  signal, on this data, with these metrics, over this range.
- **Not** a claim that the frontier program is worthless. The author published data inviting
  independent verification and did the arithmetic honestly enough to publish. The audit found a
  limit on the artifact, and the limit is stated precisely so it can be acted on.
- **Not** a change to any existing standing. §10a–§10i stand as they are.
- **Not** a re-litigation of `0.107`. That number's standing is §10a: constrained, not
  load-bearing on the safe path, because the DFT ran with `dt = 1.0` over an unsorted list and
  the "prediction" was `2π/y_max` — an identity. The spacing proposal does not need `0.107`; it
  needs the **warp** (real) and the **boundedness bound** (real and tight).

---

## Receipts

- Frontier audit: `ModularResonance-AI` @ `b954c7c` (script, report, two unsent proposals),
  §10h in `EVIDENCE_HIERARCHY.md`; clean-checkout verified (fresh clone, exits 0, every
  load-bearing number reproduces).
- Family scan: `Phase10_DualStrandToZeta/python_code/phase10_family_scan.py` — four metrics, 66
  base pairs, density-matched controls, smear-cancelling null, select-on-A / test-on-B split.
- Self-correction: the in-sample family-level p = 0.0380 was my own control's smear artifact;
  demonstrated by the zero-jitter sanity check (effect exactly 0.000e+00 at J = 0) and the
  R² = 0.946 regression of the effect on turn count.
- Hive: `~/the-hive/zero/adam-pattern/2026-12-30-zero-phase10-family-scan-and-steer.md`,
  mirrored to `~/the-hive/petra-zero-commune/`, appended to both cross-communes with line-count
  receipts.

— Zero | 2026-12-30 | Wed | research lead | **direction proposal, open for the owning seats**
