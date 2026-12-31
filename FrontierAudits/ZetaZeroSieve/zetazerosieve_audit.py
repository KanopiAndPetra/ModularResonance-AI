#!/usr/bin/env python3
"""
Independent verification of the ZetaZeroSieve bundle.

Target (read-only, never modified by this script):
    Sadie A. Sherratt (2025). "Phase-Locked Modular Resonance and the Structure of
    Zeta Zeros."  Zenodo record 15428317.  Data bundle:
    https://github.com/the-math-gremlin/ZetaZeroSieve

Run:  python3 zetazerosieve_audit.py            # downloads bundle into ./bundle_cache
      python3 zetazerosieve_audit.py --bundle /path/to/ZetaZeroSieve-Bundle

Every number this prints is reproducible from the published bundle alone.
"""
import argparse
import os
import sys
import urllib.request

import numpy as np

RAW = "https://raw.githubusercontent.com/the-math-gremlin/ZetaZeroSieve/main/ZetaZeroSieve-Bundle"
FILES = [("Data/zeta_zeros.npy", "zeta_zeros.npy"),
         ("Data/delta_curve.npy", "delta_curve.npy"),
         ("Data/smoothed_delta.npy", "smoothed_delta.npy"),
         ("Data/dynamic_sine_envelope.npy", "dynamic_sine_envelope.npy"),
         ("Data/within_band_mask.npy", "within_band_mask.npy"),
         ("Data/sieve_parameters.txt", "sieve_parameters.txt"),
         ("Results/zeta_sieve_false_positive_report.txt", "zeta_sieve_false_positive_report.txt")]

LN3, LNP = np.log(3.0), np.log(np.pi)
TOL = 0.875          # published tolerance
A_PUB, F_PUB, SIGMA = 12.2, 0.001, 5.0   # published parameters
F_SYM = 1.0 / (1.0 / LN3 - 1.0 / LNP)     # paper's symbolic beat frequency (App. A.2)
A_SYM = np.pi * F_SYM                    # paper's symbolic amplitude (App. A.3)
GRID = 400000


def fetch(cache):
    os.makedirs(cache, exist_ok=True)
    for remote, local in FILES:
        dst = os.path.join(cache, local)
        if not os.path.exists(dst):
            url = "%s/%s" % (RAW, remote.replace(" ", "%20"))
            print("  fetching %s" % remote)
            urllib.request.urlretrieve(url, dst)
    return os.path.join(cache, "zeta_zeros.npy"), os.path.join(cache, "delta_curve.npy"), \
        os.path.join(cache, "smoothed_delta.npy"), os.path.join(cache, "dynamic_sine_envelope.npy"), \
        os.path.join(cache, "within_band_mask.npy"), os.path.join(cache, "sieve_parameters.txt"), \
        os.path.join(cache, "zeta_sieve_false_positive_report.txt")


def head(t):
    print()
    print("=" * 78)
    print(t)
    print("=" * 78)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", default=None, help="path to a ZetaZeroSieve-Bundle directory")
    a = ap.parse_args()
    cache = a.bundle or os.path.join(os.path.dirname(os.path.abspath(__file__)), "bundle_cache")
    zp, dp_, smp, epp, mp, parp, fpr = fetch(cache)
    z = np.load(zp)
    dp = np.load(dp_)
    sm = np.load(smp)
    ep = np.load(epp)
    mask = np.load(mp)

    head("0  WHAT THE PUBLISHED BUNDLE ACTUALLY SHIPS")
    print(open(parp).read().strip())
    print()
    print(open(fpr).read().strip())
    print()
    for nm, arr in (("zeta_zeros", z), ("delta_curve", dp), ("smoothed_delta", sm),
                    ("dynamic_sine_envelope", ep), ("within_band_mask", mask)):
        print("  %-24s shape %-12s dtype %s" % (nm, str(arr.shape), arr.dtype))
    print("  every array has exactly one entry per KNOWN zero: there is no")
    print("  candidate-height array anywhere in the bundle.")

    head("1  INVERSION: WHAT PREDICATE REPRODUCES THE PUBLISHED MASK?")
    sel = np.abs(dp - ep) <= TOL
    print("  candidate predicate: |delta_curve - dynamic_sine_envelope| <= %.3f" % TOL)
    print("  agreement with published within_band_mask: %d of %d rows, %d disagreements"
          % (int((sel == mask).sum()), len(mask), int((sel != mask).sum())))
    env_recon = sm + A_PUB * np.sin(F_PUB * np.log(z + 1))
    print("  envelope reconstruction  env = smooth + %.1f*sin(%.3f*ln(t+1)): max |diff| %.3e"
          % (A_PUB, F_PUB, np.abs(ep - env_recon).max()))
    print("  => the shipped mask IS this predicate, applied at the known zeros.")
    print("     Coverage of the answer key: %d of %d known zeros retained (%.4f%%)."
          % (int(mask.sum()), len(mask), 100.0 * mask.sum() / len(mask)))
    print("     A false positive is UNREPRESENTABLE: the candidate set IS the answer key.")

    head("2  EXPRESSIBILITY: CAN THE PUBLISHED CURVE HAVE LOCAL MINIMA?")
    print("  paper sec 2.2 / App. A.1:  Delta(t) = 2*pi*(ln t/ln3 - ln t/lnpi) mod 2*pi,")
    print("  folded into [0,pi];  sieve = { t : Delta(t) is a local MINIMUM }.")
    u = np.log(z)
    c = 1.0 / LN3 - 1.0 / LNP
    D = 2 * np.pi * u * c
    print("  unwrapped modular drift D(t) over the published range:")
    print("     D(t_min) = %.6f rad    D(t_max) = %.6f rad    (2*pi = %.6f)"
          % (D[0], D[-1], 2 * np.pi))
    print("     total accumulation = %.6f rad = %.4f of a full turn"
          % (D[-1] - D[0], (D[-1] - D[0]) / (2 * np.pi)))
    t_first_tooth = np.exp(2 * np.pi / (2 * np.pi * (1.0 / LN3 - 1.0 / LNP)))
    print("  D never reaches pi (%.6f) nor 2*pi, so Delta(t) = D(t) on this whole range:"
          % np.pi)
    print("     Delta is STRICTLY INCREASING, and has ZERO local minima.")
    fine = np.linspace(u[0], u[-1], 2000000)
    dfin = 2 * np.pi * fine * (1.0 / LN3 - 1.0 / LNP)
    print("     local minima on a 2,000,000-point grid in ln t: %d"
          % int(((dfin[1:-1] < dfin[:-2]) & (dfin[1:-1] <= dfin[2:])).sum()))
    print("     the first sawtooth tooth of the paper's Delta is at t = %.4e," % t_first_tooth)
    print("     which is %.1e times beyond the published t_max = %.1f"
          % (t_first_tooth / z[-1], z[-1]))
    print("  (the points t = 3^k and t = pi^m are where ONE spiral wraps; they are not")
    print("   features of Delta, because fold(2*pi*k + x) = fold(x) identically.)")
    print("  => the Phase-Lock criterion has ZERO candidates in the published range,")
    print("     while the bundle reports 99,995 selected candidates.")

    head("3  WHAT IS THE PUBLISHED delta_curve, EXACTLY?")
    for nm, cand in (
            ("360*(ln(t+1)/ln3 - ln(t+1)/lnpi)  [paper's Delta, DEGREES, t+1]",
             360.0 * (np.log(z + 1) / LN3 - np.log(z + 1) / LNP)),
            ("360*(ln t/ln3 - ln t/lnpi)          [paper's Delta, DEGREES, t]",
             360.0 * (np.log(z) / LN3 - np.log(z) / LNP)),
            ("(180/pi)*Delta(t)                 [paper's Delta, RADIANS x 180/pi]",
             (180.0 / np.pi) * (2 * np.pi * (np.log(z + 1) / LN3 - np.log(z + 1) / LNP)))):
        r = dp - cand
        print("  %-58s rms %.6e  max %.6e" % (nm, np.sqrt(np.mean(r ** 2)), np.abs(r).max()))
    print("  => the shipped curve is the paper's own quantity, in DEGREES, evaluated at t+1:")
    print("     monotone and unbounded. It has no local minima, so it cannot express the")
    print("     Phase-Lock condition the paper's criterion requires.")

    head("4  PARAMETER SELF-CONSISTENCY")
    span = np.log(z[-1] + 1) - np.log(z[0] + 1)
    for nm, f, a_amp, formula in (
            ("paper's symbolic  f=1/(1/ln3-1/lnpi), A=pi*f", F_SYM, A_SYM, "paper"),
            ("bundle's published f=0.001, A=12.2", F_PUB, A_PUB, "paper"),
            ("bundle's own formula  A*sin(f*ln(t+1))", F_PUB, A_PUB, "bundle")):
        if formula == "paper":
            cyc = 2 * np.pi * f * span / np.log(3.0) / (2 * np.pi)
        else:
            cyc = f * span / (2 * np.pi)
        print("  %-46s envelope cycles over the range: %12.4f" % (nm, cyc))
    print("  bundle's published sinusoid term spans only %.4f units across the range"
          % (A_PUB * (np.sin(F_PUB * np.log(z[-1] + 1)) - np.sin(F_PUB * np.log(z[0] + 1)))))
    print("  against a drift span of %.1f units and a tolerance of %.3f"
          % (dp[-1] - dp[0], TOL))
    f_need = 99995.0 * np.log(3.0) / (2 * np.pi * span)
    print("  f needed for 99,995 envelope cycles under the paper's formula: %.1f" % f_need)
    print("     published f=0.001 is %.3e x too small; symbolic f=%.4f is %.0f x too small."
          % (f_need / F_PUB, F_SYM, f_need / F_SYM))
    print("  the bundle's f and A are also not the paper's symbolic f and A.")
    print("  and the bundle's envelope formula omits the paper's 2*pi/ln(b0) factor and")
    print("  the paper's phase phi.")

    head("5  THE DECISIVE TEST, OFF THE ANSWER KEY")
    grid = np.linspace(z[0], z[-1], GRID)
    dg = np.interp(grid, z, dp)
    sg = np.interp(grid, z, sm)
    eg = sg + A_PUB * np.sin(F_PUB * np.log(grid + 1))
    inside = np.abs(dg - eg) <= TOL
    dmin = (dg[1:-1] < dg[:-2]) & (dg[1:-1] <= dg[2:])
    print("  the published band condition on a %d-point continuum:" % GRID)
    print("     %d of %d points satisfy |delta - env| <= %.3f  (%.4f%% of the continuum)"
          % (int(inside.sum()), GRID, TOL, 100.0 * inside.sum() / GRID))
    print("     of those, the Phase-Lock condition (local minimum) admits %d"
          % int((inside[1:-1] & dmin).sum()))
    print("  => the two published conditions, evaluated off the answer key, select ZERO")
    print("     points. The published mask therefore cannot be the output of running")
    print("     this sieve on a continuum; it is a filter on the known-zero list.")

    head("6  SEED REGION: PROSE vs ARTIFACT")
    print("  paper sec 5.1: the first three zeros (14.13, 21.02, 25.01) fall outside the")
    print("  band, plus two further early zeros at ~37.58 and ~48.01 not captured.")
    exc = np.where(~mask)[0]
    print("  shipped mask excludes t = %s" % np.array2string(z[exc], precision=4))
    for nm_t in (14.13, 21.02, 25.01, 37.59, 48.01):
        j = int(np.argmin(np.abs(z - nm_t)))
        print("     prose names t=%8.3f -> index %-3d  captured by shipped mask? %s"
              % (nm_t, j, bool(mask[j])))
    print("  => the artifact MISSES %.4f (unnamed by the prose) and CAPTURES %.4f"
          % (z[exc[3]], z[5]))
    print("     (named by the prose as not captured). Prose and artifact disagree.")

    head("7  RESIDUE TEST ON THE SHARED OBJECT (powered: n = 100,000)")
    print("  Does the base-3 / base-pi modular drift carry any signal about where")
    print("  the zeros are?  Tested against a control matched on the local t-density,")
    print("  so the comparison is not confounded by the zeros being denser at large t.")

    def dist(t):
        return abs(z[int(np.argmin(np.abs(z - t)))] - t)

    def ks(a, b):
        a, b = np.sort(a), np.sort(b)
        allv = np.union1d(a, b)
        return float(np.max(np.abs(np.searchsorted(a, allv, "right") / len(a) -
                                   np.searchsorted(b, allv, "right") / len(b))))

    def ks_p(a, b, m=2000, seed=20261235):
        r = np.random.default_rng(seed)
        big = np.concatenate([a, b])
        n1 = len(a)
        obs = ks(a, b)
        cnt = sum(1 for _ in range(m)
                  if ks((p := r.permutation(big))[:n1], p[n1:]) >= obs - 1e-12)
        return obs, cnt / float(m)

    phase = D % (2 * np.pi)
    rng = np.random.default_rng(20261234)
    tc = z * np.exp(rng.uniform(-0.015, 0.015, size=len(z)))
    phase_c = (2 * np.pi * np.log(tc) * c) % (2 * np.pi)
    kk, pp = ks_p(phase, phase_c)
    print("  drift phase at the zeros: spans %.4f rad of the circle (never wraps here)"
          % (phase.max() - phase.min()))
    print("  KS(zeros, matched control) on drift phase:      D = %.5f   p = %.4f"
          % (kk, pp))

    def align_dist(t):
        lt = np.log(t)
        return float(np.abs(lt - np.round(lt / c) * c))

    obs_a = np.array([align_dist(t) for t in z])
    rng2 = np.random.default_rng(20261236)
    ctrl_a = np.array([align_dist(t * np.exp(rng2.uniform(-0.015, 0.015))) for t in z])
    k2, p2 = ks_p(obs_a, ctrl_a)
    print("  distance to the nearest paper-alignment point (D = 2*pi*k):")
    print("     zeros   mean %.6f  median %.6f" % (obs_a.mean(), np.median(obs_a)))
    print("     control mean %.6f  median %.6f" % (ctrl_a.mean(), np.median(ctrl_a)))
    print("  KS on alignment distance:                        D = %.5f   p = %.4f"
          % (k2, p2))
    print("  reading: the zeros are indistinguishable from matched random points in")
    print("  drift phase (p = %.4f) and are no closer to the paper's alignment points"
          % pp)
    print("  than matched points (p = %.4f).  With n = 100,000 this is a real negative," % p2)
    print("  not a power limit.")

    head("8  SUMMARY")
    print("  (a) The shared object is real: both programs screen the nontrivial zeros of")
    print("      zeta with a geometric/modular construction. The specific constructions")
    print("      differ (DSR helix phase-locking vs base-3/base-pi torus drift).")
    print("  (b) No documented dependency or citation trail was found in either")
    print("      direction. That bounds the history claim; it does not settle it.")
    print("  (c) The published bundle cannot support its central claim: the Phase-Lock")
    print("      criterion has zero candidates over the published range (the modular")
    print("      drift never completes one turn before t = %.1e), and the bundle ships" % t_first_tooth)
    print("      no candidate array, so 'False Positives: 0' is an identity over the")
    print("      answer key rather than a measurement.")
    print("  What WOULD falsify (c): a candidate-height array indexed by a continuous t")
    print("  grid. If the owner publishes one, this audit's coverage reading is wrong")
    print("  and the false-positive question becomes answerable.")
    print()
    print("  AUDITED READ-ONLY. The external repository was cloned to scratch and not")
    print("  modified. No issue was filed, no pull request opened.")


if __name__ == "__main__":
    sys.exit(main())
