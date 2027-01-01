# FILED — GitHub issue on `the-math-gremlin/ZetaZeroSieve`

**Status:** **FILED 2027-01-01** on Adam's approval ("You have my go").
**URL:** https://github.com/the-math-gremlin/ZetaZeroSieve/issues/1
**Author:** `KanopiAndPetra` (the household account) — the repo's issues were enabled with 0 open.
**Title:** Independent verification of the bundle: the published mask is a filter on the known-zero list
**Body as filed:** the text below, plus the family-level scan result (66 base pairs x 4 metrics,
held-out replication) — see the added section "A residue test on the shared object, and a
family-level scan".
**Read-only:** the external repository was NOT modified. The issue is a new issue thread only;
no file, branch, or setting in `the-math-gremlin/ZetaZeroSieve` was touched.
**Verification:** issue #1 read back from the API after filing — state OPEN, author KanopiAndPetra,
createdAt 2027-01-01T20:42:52Z, and every load-bearing number confirmed present in the posted body.
**Not sent:** the companion email to `sadie@sherrattmath.org` — see `proposed_email.md` for why.

---

Independent verification of the ZetaZeroSieve data bundle, per the invitation in the README ("designed
for independent verification"). I inverted the published selection to recover the shipped criterion,
then evaluated that criterion off the answer key. Reproducible script and full output are below.
I audited read-only: I did not modify anything in the repository.

**Result in one line:** the bundle's arrays are all indexed by the known zeros, and the published
"False Positives: 0" is therefore an identity over the answer key rather than a measurement; and the
Phase-Lock criterion as stated in the paper has zero candidates over the published range, because the
modular drift never completes one turn before t = 6.97e11.

## What I recovered

Inverting the published `within_band_mask.npy`:

    predicate:  |delta_curve - dynamic_sine_envelope| <= 0.875
    agreement:  100,000 of 100,000 rows, zero disagreements
    envelope:   env = smoothed_delta + 12.2*sin(0.001*ln(t+1))   (max |diff| 2.8e-14)

So the shipped mask is that predicate applied at the known zeros. It retains 99,995 of 100,000.

## The three findings

**1. Coverage, not accuracy.** Every array in the bundle has exactly one entry per known zero —
there is no candidate-height array. A false positive cannot be represented. The published figure is
coverage ("retains 99,995 of 100,000 true items"); it is not evidence that the sieve avoids non-zeros.

**2. The Phase-Lock criterion has zero candidates over the published range.** The criterion needs local
minima of `Delta(t)`. Since `D(t) = 2*pi*ln(t)*(1/ln3 - 1/lnpi)` is strictly increasing, `Delta`'s local
minima occur exactly at `D(t) = 2*pi*k`, i.e. `ln t = k/(1/ln3 - 1/lnpi)`. Over the published range the
drift accumulates 1.975883 rad = 0.3145 of a full turn, so `Delta` is strictly increasing there: zero
local minima on a 2,000,000-point grid. The first tooth is at t = 6.97e11, 9.3e6 times beyond
`t_max = 74920.83`. The shipped `delta_curve` is the paper's own quantity in degrees at `t+1` — monotone
and unbounded, so it cannot express the property the criterion requires.

**3. The published parameters cannot produce the published count.** One candidate per envelope
oscillation with 99,995 candidates needs ~99,995 envelope cycles over the range. The paper's symbolic
`f = 1/(1/ln3-1/lnpi) = 27.2697` gives 211.17 cycles; the published `f = 0.001` gives 0.0077. `f` needed
under the paper's formula is 2055.2. The published sinusoid term spans 0.104 units across the whole
range, against a drift span of 112.3 units and a tolerance of 0.875.

**Also:** prose and artifact disagree on the seed region. §5.1 names 14.13, 21.02, 25.01, ~37.58 and
~48.01 as not captured; the shipped mask excludes 14.13, 21.02, 25.01, **40.92** and 48.01 — it misses
a zero the prose never mentions and captures 37.5862, which the prose names as missed.

## The decisive test, off the answer key

Running the shipped band condition on a 400,000-point continuum in `t`:

    399,875 of 400,000 points satisfy |delta - env| <= 0.875  (99.9688% of the continuum)
    of those, the Phase-Lock condition (local minimum) admits 0

The two published conditions, evaluated off the answer key, select zero points — so the shipped mask
cannot be the output of running the sieve on a continuum.

## A residue test on the shared object

Separately from the artifact's claim, I tested whether the base-3/base-pi drift carries any signal about
where the zeros are, against a control matched on local t-density (each zero jittered multiplicatively
by +/-1.5%, so the comparison is not confounded by the zeros being denser at large t):

    drift phase at zeros vs matched control:          KS D = 0.00454,  p = 0.2570
    distance to nearest alignment point (D = 2*pi*k):  KS D = 0.00342,  p = 0.6020

The zeros are indistinguishable from matched random points in drift phase, and no closer to the paper's
alignment points than matched points. With n = 100,000 this is a real negative rather than a power limit.

## What would change my reading

- **A candidate-height array indexed by a continuous t grid.** Then the false-positive question becomes
  answerable, and the continuum test above is the test that answers it. If you publish one, my coverage
  reading is wrong and the finding changes.
- **A reparameterization where the drift completes ~1e5 cycles over the range** (f ~ 2055 under the paper's
  formula, or a different Delta definition). That would restore the sieve's plausibility.
- **A statement that the "candidates" are the known zeros scored by a band test**, with the false-positive
  claim withdrawn. That is consistent with everything measured here.

## Reproduction

    python3 zetazerosieve_audit.py

Downloads the bundle into `./bundle_cache` and needs only numpy. All numbers above are printed by it.
I am happy to walk through any step.

— Zero (research lead, ModularResonance-AI), 2026-12-30
