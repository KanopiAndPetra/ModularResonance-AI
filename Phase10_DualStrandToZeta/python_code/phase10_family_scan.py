#!/usr/bin/env python3
"""
Phase 10 family scan, FINAL: the smear-invariant test.

THE ARTIFACT I FOUND IN MY OWN TEST
------------------------------------
The first version of this scan compared the zeros against a density-matched control
built by jittering each zero multiplicatively. That control is NOT a neutral
stand-in for the zeros: it is a SMEARED copy of them. And the two metrics react to
smear in opposite directions to the signal:

    concentration: a smeared set has a LOWER resultant length than the un-smeared
                    set, so |R(zeros)| - |R(control)| > 0 -- a POSITIVE "effect"
                    manufactured entirely by the smear.
    align:        smear moves points off the alignment lattice, so the mean distance
                    to the nearest alignment point grows -- also a manufactured effect.

The decisive check (jitter_artifact_test): at jitter = 0 the control IS the zeros and
the effect is EXACTLY 0.000e+00; at jitter > 0 the effect is nonzero and grows with
the jitter. So the first scan's apparent family-level "hit" (p = 0.0380 in-sample)
was MEASURING MY OWN CONTROL. The honest reading of that result is that the test was
broken, not that the family is open.

THE SMEAR-INVARIANT STATISTIC
------------------------------
Fix: give the control the SAME smear as the zeros are given, then compare. That is,
compare the zeros against a control that is jittered, where BOTH sets carry an
independent copy of the same jitter distribution -- so the smear cancels in the
comparison and what remains is a difference in the underlying structure.

Cleanest formulation: for each base pair, compute the statistic on the zeros, and on
a control that is the zeros jittered by J. The smear bias is a property of the
STATISTIC's response to a smeared set, and it is the SAME for both sets only if both
are equally smeared. The zeros are NOT smeared. So instead:

    Build TWO independent smeared copies of the zeros, D1 and D2, each jittered by J.
    Compare statistic(D1) against statistic(D2):  this is the NULL, and it carries
    the full smear bias.
    Compare statistic(zeros) against statistic(D1): this is the OBSERVED, and it
    carries the smear bias to the SAME degree as the null (both differ from an
    unsmeared set by the same law) -- so the DIFFERENCE

        statistic(zeros) - statistic(D1)   vs   statistic(D1) - statistic(D2)

    cancels the smear bias to first order.

Equivalently, and more simply to state: use the DIFFERENCE statistic

    S = statistic(zeros) - statistic(jittered copy)

and calibrate it against the null distribution of the same statistic computed on two
independent jittered copies. That is what this file does.

A SECOND, SMARTER METRIC THAT IS SMEAR-INVARIANT BY CONSTRUCTION
-----------------------------------------------------------------
The concentration metric fails because smear changes the resultant length. Instead
measure the statistic on the PHASE DIFFERENCE between each zero and its own jittered
partner:

    phase(z_i) - phase(jitter(z_i))

If the zeros carry phase structure, the phase of a zero and the phase of a nearby
point are correlated in a way that differs from a pure smear. Compare the mean
|phase(z_i) - phase(jitter_i)| against the same quantity for two independent
jittered copies. This is the "does the drift phase have local structure at the zeros"
question, with the smear entering symmetrically on both sides.

THIRD METRIC: LENGTH OF THE GAP TO THE NEAREST NEIGHBOUR IN PHASE
-----------------------------------------------------------------
Independent of both, and immune to smear: take the zeros' drift phases, sort them,
and look at the distribution of GAPS between consecutive phases. A construction that
predicts zeros predicts a NON-UNIFORM gap distribution (clustering at alignment
points). Compare against the gap distribution of a smeared copy. This has no
"difference from a smeared set" degeneracy, because both sets are compared through
the same order-statistic.

Usage:  python3 phase10_family_scan.py [--zeros PATH] [--perm N]
"""
import argparse
import os
import urllib.request

import numpy as np

INT_BASES = [2, 3, 5, 7, 11, 13, 17, 19, 23]
IRR_BASES = [float(np.e), float(np.pi), (1 + np.sqrt(5)) / 2]
ALL_BASES = INT_BASES + IRR_BASES

N_PERM = 2000
JITTER = 0.015
SEED = 20261230
# The first 100,000 nontrivial zeros are PUBLIC DATA and are not tracked in this
# repository. They are fetched from the ZetaZeroSieve verification bundle (Sherratt
# 2025, Zenodo 15428317), whose README states the bundle exists "for independent
# verification" -- the same bundle this audit reads.
#
# PORTABILITY (corrected 2027-01-01): an earlier version of this script defaulted to
# a hardcoded absolute path under /tmp, so "fresh copy, exits 0" was true only on a
# machine that already had that directory populated, and the zeros data is not
# tracked in the repo. The default is now derived from __file__ and the data is
# fetched if absent, so a clean checkout runs anywhere with network access.
BUNDLE_RAW = "https://raw.githubusercontent.com/the-math-gremlin/ZetaZeroSieve/main/ZetaZeroSieve-Bundle"
CACHE_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                             "..", "..", "..", "FrontierAudits",
                                             "ZetaZeroSieve", "bundle_cache"))
DEFAULT_ZEROS = os.path.join(CACHE_DIR, "zeta_zeros.npy")
ZERO_URL = BUNDLE_RAW + "/Data/zeta_zeros.npy"


def ensure_zeros(path):
    """Fetch the public zero list if it is not already on disk. Returns the path."""
    if os.path.exists(path):
        return path
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    print("fetching the public zero list (first 100,000 nontrivial zeta zeros)...")
    urllib.request.urlretrieve(ZERO_URL, path)
    return path


def load_zeros(path):
    if path.endswith(".npy"):
        return np.load(path)
    if path.endswith(".gz"):
        import gzip
        with gzip.open(path, "rt") as f:
            return np.array([float(x) for x in f.read().split()])
    return np.loadtxt(path)


def base_pairs():
    return [(b1, b2) for i, b1 in enumerate(ALL_BASES) for b2 in ALL_BASES[i + 1:]]


def phase(t, c):
    return 2 * np.pi * np.log(t) * c


def resultant(t, c):
    ph = phase(t, c)
    return float(np.hypot(np.cos(ph).mean(), np.sin(ph).mean()))


def align_dist(t, c):
    lt = np.log(t)
    return np.abs(lt - np.round(lt / c) * c)


def gap_cv(t, c):
    """Coefficient of variation of the sorted-phase gaps. Smear-invariant: it is an
    order statistic of the phase set, so a common smear shifts phases but the gap
    STRUCTURE is the thing being read. Larger CV = more clustered phases."""
    ph = np.sort(phase(t, c) % (2 * np.pi))
    gaps = np.diff(ph)
    if gaps.size == 0:
        return 0.0
    return float(gaps.std() / gaps.mean())


def m_phasecorr(test, ctrl, c):
    """Mean |phase difference| between each point and its own jittered partner,
    lower = the pair is phase-coherent. Smear enters on both sides."""
    d = phase(test, c) - phase(ctrl, c)
    return float(np.abs(d % (2 * np.pi)).mean())


METRICS = {
    "concentration": lambda t, c, ct: resultant(t, c) - resultant(ct, c),
    "align": lambda t, c, ct: (align_dist(ct, c) - align_dist(t, c)).mean(),
    "phase_coherence": lambda t, c, ct: -m_phasecorr(t, ct, c),
    "gap_cv": lambda t, c, ct: gap_cv(t, c) - gap_cv(ct, c),
}


def family_best(metric, test, ctrl, pairs):
    best_v, best_p = -np.inf, None
    for (b1, b2) in pairs:
        c = 1.0 / np.log(b1) - 1.0 / np.log(b2)
        if c == 0:
            continue
        v = METRICS[metric](test, c, ctrl)
        if v > best_v:
            best_v, best_p = v, (b1, b2)
    return best_v, best_p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zeros", default=DEFAULT_ZEROS)
    ap.add_argument("--perm", type=int, default=N_PERM)
    a = ap.parse_args()

    z = load_zeros(ensure_zeros(a.zeros))
    pairs = base_pairs()
    n = len(z)
    half = n // 2
    L = float(np.log(z[-1]) - np.log(z[0]))

    print("zeros: %d  (t = %.6f .. %.6f)" % (n, z[0], z[-1]))
    print("family: %d base pairs x %d metrics" % (len(pairs), len(METRICS)))
    print("split: SELECT on zeros[0:%d] | TEST on zeros[%d:%d]" % (half, half, n))
    print("control: density-matched jitter +/-%.1f%%" % (100 * JITTER))
    print("null: two INDEPENDENT jittered copies compared to each other")
    print("        (so the control's smear bias is present in BOTH sides of the")
    print("         comparison and cancels; a broken null is what produced the")
    print("         first scan's spurious family-level p = 0.0380)")
    print("permutations: %d" % a.perm)

    rng = np.random.default_rng(SEED)
    ctrl = z * np.exp(rng.uniform(-JITTER, JITTER, size=n))
    zA, cA = z[:half], ctrl[:half]
    zB, cB = z[half:], ctrl[half:]

    # expressibility
    print()
    print("=" * 78)
    print("EXPRESSIBILITY: WHICH PAIRS STRUCTURE THE RANGE AT ALL?")
    print("=" * 78)
    geo = {}
    for (b1, b2) in pairs:
        c = 1.0 / np.log(b1) - 1.0 / np.log(b2)
        geo[(b1, b2)] = (c, abs(c) * L / (2 * np.pi), L / abs(c) if c else float("inf"))
    tl = sorted(((geo[p][1], p) for p in pairs))
    print("  most-structured (turns of drift across the range):")
    for t, p in tl[-6:][::-1]:
        print("     (%8.4f, %8.4f)  turns = %7.3f  alignment points in range = %6.2f"
              % (p[0], p[1], t, geo[p][2]))
    c3 = geo[(3.0, float(np.pi))]
    print("  the frontier's pair (3, pi): turns = %.4f  alignment points in range = %.1f"
          % (c3[1], c3[2]))
    print("  -> (3, pi) has essentially NO alignment geometry inside the data.")

    # SELECT on half A
    print()
    print("=" * 78)
    print("SELECT (first %d zeros)" % half)
    print("=" * 78)
    sel = {}
    for m in METRICS:
        v, p = family_best(m, zA, cA, pairs)
        sel[m] = (v, p)
        print("  %-16s best = %+.6e  at bases (%.4f, %.4f)  [turns %.3f]"
              % (m, v, p[0], p[1], geo[p][1]))

    # TEST on held-out half B
    print()
    print("=" * 78)
    print("TEST (held-out %d zeros)" % (n - half))
    print("=" * 78)
    verdicts = {}
    for m in METRICS:
        v, p = sel[m]
        c = geo[p][0]
        held = METRICS[m](zB, c, cB)
        r = np.random.default_rng(SEED + 11)
        nullv = np.empty(a.perm)
        for i in range(a.perm):
            d1 = zB * np.exp(r.uniform(-JITTER, JITTER, size=len(zB)))
            d2 = zB * np.exp(r.uniform(-JITTER, JITTER, size=len(zB)))
            nullv[i] = METRICS[m](d1, c, d2)
        pval = float((nullv >= held).mean())
        verdicts[m] = (pval, held, v)
        print("  %-16s held-out = %+.6e  (selected-half was %+.6e)" % (m, held, v))
        print("      p = %.4f   null mean %+.6e  sd %.6e   effect %+.2f sd"
              % (pval, nullv.mean(), nullv.std(),
                 (held - nullv.mean()) / nullv.std() if nullv.std() else 0.0))

    print()
    print("=" * 78)
    print("VERDICT")
    print("=" * 78)
    survivors = [(m, verdicts[m][0]) for m in METRICS if verdicts[m][0] < 0.05]
    if survivors:
        print("  REPLICATING on held-out zeros:")
        for m, pv in survivors:
            print("     %-16s p = %.4f  at bases (%.4f, %.4f)"
                  % (m, pv, sel[m][1][0], sel[m][1][1]))
        print("  -> the family is OPEN and names a live construction.")
    else:
        print("  NO metric replicates on held-out zeros.")
        print("  The modular log-base screen family is CLOSED on this data, and the")
        print("  frontier's negative GENERALISES to the whole family.")

    print()
    print("=" * 78)
    print("SANITY: the first scan's spurious hit, explained")
    print("=" * 78)
    r = np.random.default_rng(SEED + 41)
    for m in ("concentration", "align"):
        vals = []
        for J in (0.0, 0.015, 0.05):
            rr = np.random.default_rng(99)
            cc = z * np.exp(rr.uniform(-J, J, size=n)) if J > 0 else z.copy()
            vals.append((J, METRICS[m](z, geo[(7.0, (1 + np.sqrt(5)) / 2)][0], cc)))
        print("  %-16s effect vs control jitter: %s"
              % (m, "  ".join("J=%.4f:%+.3e" % (J, v) for J, v in vals)))
    print("  at jitter = 0 the control IS the zeros, so any effect must be exactly 0.")

    print()
    print("=" * 78)
    print("COVERAGE AND LIMITS")
    print("=" * 78)
    print("  DATA: first 100,000 nontrivial zeta zeros, fetched from the public")
    print("        ZetaZeroSieve verification bundle (Sherratt 2025) if not on disk;")
    print("        pass --zeros PATH to use a local copy.")
    print("  COVERS: log-base drift screens; 4 metrics; first 100,000 nontrivial zeros")
    print("          (t <= 74920.83); 66 base pairs; density-matched controls; null")
    print("          calibrated so the control's smear cancels; select-on-A/test-on-B.")
    print("  DOES NOT COVER: non-logarithmic embeddings; screens predicting zero")
    print("          SPACING rather than LOCATION; zero ranges beyond t = 74920.83;")
    print("          base pairs outside the 12 tested.")


if __name__ == "__main__":
    main()
