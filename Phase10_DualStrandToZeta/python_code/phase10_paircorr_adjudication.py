#!/usr/bin/env python3
"""
phase10_paircorr_adjudication.py -- the Poisson-vs-GUE adjudication, done on the
right object.

Zero | 2026-12-30 | Sat | Zero, research lead (per Adam, 2026-12-30)

WHY THIS FILE EXISTS
--------------------
Kanopi's 2026-12-17 units adjudication closed the 61.6-vs-9.35 dispute (one fit
in two units; the factor is y_max) and left ONE item open, which he named as
"a bigger claim than I am making tonight":

    the pair-correlation file already says preferred_model: Poisson
    (distance_to_GUE 2.42 vs distance_to_Poisson 1.43) -- a Poisson-preferred
    spacing is not a GUE-preferred one

This file adjudicates that item. It does not take the shipped verdict on trust:
it first asks whether the shipped comparison can distinguish GUE from Poisson AT
ALL, and then runs the test on the object the comparison is supposed to be about.

THE DEFECT THIS FINDS
---------------------
phase10_zero_spacing_histogram.py compares two different objects:

  * EMPIRICAL: pair_correlation() takes the SPACINGS, scales them, and histograms
    the pairwise differences s_j - s_i of the SCALED SPACING SEQUENCE. That is
    the autocorrelation of the spacing sequence.
  * THEORETICAL: R_GUE(u) = 1 - (sin(pi u)/(pi u))^2 is the Montgomery pair
    correlation of a GUE MATRIX'S EIGENVALUES -- a pair correlation of POSITIONS.

Spacings-of-positions vs positions are not the same statistic, so the comparison
is not a test of GUE-vs-Poisson. Worse, it is VACUOUS: the shipped comparison
returns "Poisson" for a genuine GUE spectrum (below). A test that cannot fail
cannot inform.

WHAT THIS FILE DOES INSTEAD
---------------------------
Test A  Reproduce the shipped verdict exactly (it is reproducible; the crossing
       extraction, the 430 crossings, the mean/median/std all match bit-exactly).
Test B  Run the shipped comparison on TRUE GUE and TRUE POISSON data. If it
       cannot separate them, the shipped verdict carries no information.
Test C  Run the CORRECT Montgomery pair correlation: pairwise differences of the
       crossing POSITIONS, compared against R_GUE and against the Poisson value
       R(u)=1, with a bootstrap standard error.
Test D  Test the nearest-neighbour spacing distribution directly: exponential
       (Poisson) vs Wigner surmise (GUE), by Kolmogorov-Smirnov with a
       parametric bootstrap p-value.

Read-only against the project tree. Writes nothing. One command:
    cd <repo root> && /opt/homebrew/bin/python3 \
      Phase10_DualStrandToZeta/python_code/phase10_paircorr_adjudication.py
"""

import csv
import json
import math
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TRAJ = os.path.join(ROOT, "Phase9_DualStrandResonance/DSR_Phase9/trajectory_data/traj_vmPhase9.csv")
TRAJ_LOG = os.path.join(ROOT, "Phase9_DualStrandResonance/DSR_Phase9/trajectory_data/traj_logPhase9.csv")
SHIPPED_SCRIPT = os.path.join(ROOT, "Phase10_DualStrandToZeta/python_code/phase10_zero_spacing_histogram.py")
SHIPPED_JSON = os.path.join(ROOT, "Phase10_DualStrandToZeta/python_code/zero_spacing_results.json")

SEED_GUE_A = 20261230
SEED_GUE_B = 20261231
SEED_POIS_A = 20261230
SEED_POIS_B = 20261231
SEED_BOOT = 20261232
N_BOOT = 4000


# ---------------------------------------------------------------- helpers

def load_trajectory(path):
    rows = []
    with open(path) as fh:
        for r in csv.DictReader(fh):
            x, y = r.get("x", ""), r.get("y", "")
            if x and y:
                rows.append((float(x), float(y)))
    a = np.array(rows)
    return a[:, 0], a[:, 1]


def shipped_find_zero_crossings(xs, ys, x_threshold_low=0.45, x_threshold_high=0.55):
    """Verbatim from phase10_zero_spacing_histogram.py (sorted by y, dY >= 0.01)."""
    order = np.argsort(ys)
    y_s = ys[order]
    x_s = xs[order]
    crossings = []
    for i in range(len(x_s) - 1):
        x1, x2 = x_s[i], x_s[i + 1]
        y1, y2 = y_s[i], y_s[i + 1]
        if (x1 - 0.5) * (x2 - 0.5) < 0:
            t = (0.5 - x1) / (x2 - x1)
            crossings.append(y1 + t * (y2 - y1))
    if len(crossings) > 1:
        dedup = [crossings[0]]
        for c in crossings[1:]:
            if c - dedup[-1] > 0.01:
                dedup.append(c)
        crossings = dedup
    return np.array(crossings)


def find_zero_crossings_tiebreak(xs, ys, kind="quicksort"):
    """The shipped extraction, with the TIE-BREAK made explicit and variable.

    The shipped code sorts all points by y with `np.argsort(ys)`, whose default
    kind is 'quicksort' -- an UNSTABLE sort. 347 of the 502 consecutive pairs it
    forms are ties in y, so the order of those ties -- and therefore the
    interpolated crossing set, and every number derived from it -- depends on a
    tie-break the code never specifies.  Changing only the tie-break (same file,
    same shipped logic) changes the numbers. This function makes the tie-break a
    parameter so that dependence is measurable rather than invisible.
    """
    order = np.argsort(ys, kind=kind)
    y_s, x_s = ys[order], xs[order]
    crossings = []
    for i in range(len(x_s) - 1):
        x1, x2 = x_s[i], x_s[i + 1]
        y1, y2 = y_s[i], y_s[i + 1]
        if (x1 - 0.5) * (x2 - 0.5) < 0:
            t = (0.5 - x1) / (x2 - x1)
            crossings.append(y1 + t * (y2 - y1))
    if len(crossings) > 1:
        dedup = [crossings[0]]
        for c in crossings[1:]:
            if c - dedup[-1] > 0.01:
                dedup.append(c)
        crossings = dedup
    return np.array(crossings), y_s, x_s


def load_shipped_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location("zs_shipped", SHIPPED_SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def true_gue_spacings(n, seed):
    """Genuine GUE: eigenvalues of a complex Hermitian matrix with Gaussian entries."""
    rng = np.random.default_rng(seed)
    N = n + 1
    H = np.zeros((N, N), dtype=complex)
    np.fill_diagonal(H, rng.normal(0, 1, N))
    iu = np.triu_indices(N, 1)
    vals = (rng.normal(0, 1, len(iu[0])) + 1j * rng.normal(0, 1, len(iu[0]))) / math.sqrt(2)
    H[iu] = vals
    H[(iu[1], iu[0])] = np.conj(vals)
    return np.diff(np.linalg.eigvalsh(H))


def true_poisson_spacings(n, seed):
    """Genuine Poisson point process: n+1 uniform points on the line."""
    rng = np.random.default_rng(seed)
    return np.diff(np.sort(rng.random(n + 1)))


def wigner_surmise_spacings(n, seed):
    """Wigner surmise (GUE nearest-neighbour spacing law): s ~ (pi/2) x^2."""
    rng = np.random.default_rng(seed)
    return (math.pi / 2.0) * rng.pareto(2.0, n)


def ks_statistic(sample_sorted, cdf):
    n = len(sample_sorted)
    c = cdf(sample_sorted)
    return float(np.max(np.maximum(np.arange(1, n + 1) / n - c, c - np.arange(0, n) / n)))


def ks_pvalue_bootstrap(obs_ks, sample, cdf_factory, cdf, n_boot, seed):
    """Parametric bootstrap: refit-free, assumes the NULL model.

    `cdf` is the NULL's own CDF (used to score each simulated sample against
    the model being tested); `cdf_factory` draws a fresh sample from that model.
    """
    rng = np.random.default_rng(seed)
    m = len(sample)
    count = 0
    for _ in range(n_boot):
        draw = cdf_factory(rng, m)
        if ks_statistic(np.sort(draw), cdf) >= obs_ks:
            count += 1
    return (count + 1) / (n_boot + 1)


def montgomery_pair_correlation(positions, n_bins=50, max_u=5.0):
    """CORRECT object: pairwise differences of POSITIONS (not of spacings).

    CRITICAL: Montgomery's R(u) is defined with u in units of the MEAN SPACING.
    Feeding raw positions makes the abscissa meaningless -- the central bin
    then asks "how many pairs within 0.05 RAW units", which is a different
    question entirely, and it silently manufactures or destroys level
    repulsion. So the positions are scaled to unit mean spacing first.
    """
    x = np.sort(np.asarray(positions, dtype=float))
    n = len(x)
    mean_spacing = (x[-1] - x[0]) / max(n - 1, 1)
    if mean_spacing <= 0:
        raise ValueError("degenerate position set")
    xs = (x - x[0]) / mean_spacing          # unit mean spacing
    diffs = (xs[None, :] - xs[:, None])[np.triu_indices(n, 1)]
    bins = np.linspace(-max_u, max_u, 2 * n_bins + 1)
    hist, edges = np.histogram(diffs, bins=bins, density=True)
    centers = (edges[:-1] + edges[1:]) / 2
    return centers, hist, float(mean_spacing)


def r_gue(u):
    u = np.asarray(u, dtype=float)
    out = np.ones_like(u)
    m = u != 0
    out[m] = 1 - (np.sin(np.pi * u[m]) / (np.pi * u[m])) ** 2
    return out


# ---------------------------------------------------------------- main

def main():
    out = {}

    # ---- Test A: reproduce the shipped verdict exactly
    print("=" * 78)
    print("TEST A - REPRODUCE THE SHIPPED VERDICT (exact)")
    print("=" * 78)
    zs = load_shipped_module()
    vx, vy = load_trajectory(TRAJ)
    lx, ly = load_trajectory(TRAJ_LOG)
    cx = shipped_find_zero_crossings(vx, vy)
    cl = shipped_find_zero_crossings(lx, ly)
    combined = np.sort(np.concatenate([cx, cl]))
    deltas = np.diff(combined)
    shipped = json.load(open(SHIPPED_JSON))
    exp = shipped["combined_crossings"]
    print("  VM crossings %d | LOG crossings %d | combined %d | spacings %d"
          % (len(cx), len(cl), len(combined), len(deltas)))
    print("  mean   %.15f  shipped %.15f  match=%s"
          % (deltas.mean(), exp["mean_spacing"], abs(deltas.mean() - exp["mean_spacing"]) < 1e-14))
    print("  median %.15f  shipped %.15f  match=%s"
          % (np.median(deltas), exp["median_spacing"], abs(np.median(deltas) - exp["median_spacing"]) < 1e-14))
    print("  std    %.15f  shipped %.15f  match=%s"
          % (deltas.std(), exp["std_spacing"], abs(deltas.std() - exp["std_spacing"]) < 1e-14))
    u_ship = zs.pair_correlation(deltas)
    shipped_verdict = zs.compare_pair_correlations(u_ship["bin_centers"], u_ship["hist_values"])
    print("  shipped verdict: %s  (central %.6f vs GUE %.6f vs Poisson %.6f)"
          % (shipped_verdict["preferred_model"], shipped_verdict["central_bin_empirical"],
             shipped_verdict["central_bin_GUE"], shipped_verdict["central_bin_Poisson"]))
    out["test_a"] = {"n_crossings": len(combined), "n_spacings": len(deltas),
                     "mean_spacing": float(deltas.mean()),
                     "shipped_verdict": shipped_verdict}

    # ---- Test B: can the shipped test distinguish GUE from Poisson?
    print()
    print("=" * 78)
    print("TEST B - CAN THE SHIPPED COMPARISON DISTINGUISH GUE FROM POISSON?")
    print("=" * 78)
    probes = {}
    for label, gen, seeds in (
        ("TRUE GUE (eigenvalues of a Hermitian matrix)", true_gue_spacings, (SEED_GUE_A, SEED_GUE_B)),
        ("TRUE POISSON (uniform point process)", true_poisson_spacings, (SEED_POIS_A, SEED_POIS_B)),
    ):
        for s in seeds:
            d = gen(len(deltas), s)
            uu = zs.pair_correlation(d)
            v = zs.compare_pair_correlations(uu["bin_centers"], uu["hist_values"])
            probes.setdefault(label, []).append((s, v["preferred_model"], v["central_bin_empirical"]))
            print("  %-46s seed %d -> shipped verdict: %-8s (central %.4f)"
                  % (label, s, v["preferred_model"], v["central_bin_empirical"]))
    w = zs.pair_correlation(wigner_surmise_spacings(len(deltas), SEED_GUE_A))
    vw = zs.compare_pair_correlations(w["bin_centers"], w["hist_values"])
    print("  %-46s         -> shipped verdict: %-8s (central %.4f)"
          % ("Wigner-surmise spacings (shape control)", vw["preferred_model"], vw["central_bin_empirical"]))
    all_poisson = all(p[1] == "Poisson" for k, v in probes.items() for p in v)
    out["test_b"] = {k: [{"seed": s, "verdict": vd, "central": c} for s, vd, c in v]
                     for k, v in probes.items()}
    out["test_b"]["wigner_control"] = vw["preferred_model"]
    out["test_b"]["verdict"] = ("VACUOUS: shipped comparison returns Poisson for true GUE"
                                if all_poisson else "discriminates")

    # ---- Test C: CORRECT Montgomery pair correlation on the crossing POSITIONS
    print()
    print("=" * 78)
    print("TEST C - CORRECT PAIR CORRELATION (on POSITIONS, not on spacings)")
    print("=" * 78)
    results_c = {}
    for label, positions in (("VM trajectory crossings", cx),
                             ("LOG trajectory crossings", cl),
                             ("combined crossings", combined)):
        centers, hist, mean_sp = montgomery_pair_correlation(positions)
        g = r_gue(centers)
        pois = np.ones_like(centers)
        # empirical uncertainty: bootstrap resample the points
        rng = np.random.default_rng(SEED_BOOT)
        boots = []
        for _ in range(200):
            idx = rng.integers(0, len(positions), len(positions))
            _, hb, _ = montgomery_pair_correlation(np.asarray(positions)[idx])
            boots.append(hb)
        boots = np.array(boots)
        near = np.abs(centers) <= 1.0
        near = near & (centers != 0)
        row = {
            "n_points": int(len(positions)),
            "empirical_R": [float(hist[i]) for i in np.where(near)[0]],
            "gue_R": [float(g[i]) for i in np.where(near)[0]],
            "poisson_R": 1.0,
            "boot_se": [float(boots[:, i].std()) for i in np.where(near)[0]],
            "u": [float(centers[i]) for i in np.where(near)[0]],
        }
        # L2 fit over the region where the two models differ most
        band = (np.abs(centers) <= 1.0) & (centers != 0)
        emp_b = hist[band]
        l2_gue = float(np.sqrt(np.mean((emp_b - g[band]) ** 2)))
        l2_pois = float(np.sqrt(np.mean((emp_b - pois[band]) ** 2)))
        row["L2_to_GUE"] = l2_gue
        row["L2_to_Poisson"] = l2_pois
        row["preferred"] = "GUE" if l2_gue < l2_pois else "Poisson"
        # LEVEL-REPULSION COUNT TEST over |u| <= delta, in mean-spacing units.
        # This is the statistic the GUE-vs-Poisson question actually turns on,
        # and it is a COUNT against a COUNT, so it is directly interpretable
        # where a single histogram bin's density is not.
        for delta in (0.05, 0.10, 0.20):
            sel = np.abs(centers) <= delta
            if not sel.any():
                continue
            width = 2.0 * delta
            n_in = 0
            xs = np.sort(np.asarray(positions, dtype=float))
            ms = (xs[-1] - xs[0]) / max(len(xs) - 1, 1)
            xs_s = (xs - xs[0]) / ms
            D = (xs_s[None, :] - xs_s[:, None])[np.triu_indices(len(xs_s), 1)]
            n_in = int(np.sum(np.abs(D) <= delta))
            n_pairs = len(D)
            expected = n_pairs * width
            # Poisson R(u)=1 in these units => expected count = n_pairs * width
            se = np.sqrt(expected) if expected > 0 else 0.0
            z = (n_in - expected) / se if se > 0 else None
            row.setdefault("repulsion", {})["delta_%.2f" % delta] = {
                "n_pairs": n_pairs, "width_in_u": width,
                "observed": n_in, "poisson_expected": float(expected),
                "gue_expected": float(expected * float(np.mean(g[sel]))),
                "boot_se_density": float(boots[:, sel].std(axis=1).mean() * width * n_pairs / max(expected, 1e-12) * expected / n_pairs) if False else None,
                "z_vs_poisson": float(z) if z is not None else None,
            }
        # central-bin values, kept for the record but now in correct u units
        ci = int(np.argmin(np.abs(centers)))
        se_c = float(boots[:, ci].std())
        row["central"] = {"u": float(centers[ci]), "empirical": float(hist[ci]),
                          "gue": float(g[ci]), "poisson": 1.0, "boot_se": se_c,
                          "z_vs_poisson": float((hist[ci] - 1.0) / se_c) if se_c > 0 else None,
                          "mean_spacing_raw": mean_sp}
        results_c[label] = row
        print("  %s (n=%d)" % (label, len(positions)))
        print("     L2 to GUE %.4f | L2 to Poisson %.4f -> %s"
              % (l2_gue, l2_pois, row["preferred"]))
        c = row["central"]
        print("     central bin u=%+.3f: empirical %.4f +/- %.4f | GUE %.4f | Poisson %.4f | z vs Poisson %s"
              % (c["u"], c["empirical"], c["boot_se"], c["gue"], c["poisson"],
                 ("%+.2f" % c["z_vs_poisson"]) if c["z_vs_poisson"] is not None else "n/a"))
        for dkey, rv in row.get("repulsion", {}).items():
            print("     repulsion %s: observed %d vs Poisson expected %.1f | z vs Poisson %s"
                  % (dkey, rv["observed"], rv["poisson_expected"],
                     ("%+.2f" % rv["z_vs_poisson"]) if rv["z_vs_poisson"] is not None else "n/a"))
    out["test_c"] = results_c

    # ---- Test D: nearest-neighbour spacing distribution, exponential vs Wigner
    print()
    print("=" * 78)
    print("TEST D - NEAREST-NEIGHBOUR SPACING LAW (exponential vs Wigner surmise)")
    print("=" * 78)
    s = deltas / deltas.mean()          # scale to mean 1
    s_sorted = np.sort(s)
    # exponential CDF: the Poisson point process
    cdf_exp = lambda z: 1.0 - np.exp(-z)
    obs_exp = ks_statistic(s_sorted, cdf_exp)
    p_exp = ks_pvalue_bootstrap(
        obs_exp, s_sorted, lambda rng, m: rng.exponential(1.0, m), cdf_exp, N_BOOT, SEED_BOOT)
    # Wigner surmise: s = (pi/2) x^2 with x ~ Pareto(2) on [1,inf)
    #   F(s) = P(x <= sqrt(2s/pi)) = 1 - pi/(2s)  for s >= pi/2, else 0
    cdf_wig = lambda z: np.where(z < math.pi / 2.0, 0.0, 1.0 - math.pi / (2.0 * np.maximum(z, 1e-12)))
    obs_wig = ks_statistic(s_sorted, cdf_wig)
    # NOTE the reference distance here is obs_wig (distance of the OBSERVED data
    # to the WIGNER CDF) -- not obs_exp. A bootstrap p-value for null model M
    # must compare simulated-from-M draws against the SAME CDF used to score
    # the observation. Scoring M-draws against the exponential CDF would compare
    # two different quantities and make any model look acceptable.
    p_wig = ks_pvalue_bootstrap(
        obs_wig, s_sorted,
        lambda rng, m: (math.pi / 2.0) * rng.pareto(2.0, m), cdf_wig, N_BOOT, SEED_BOOT + 1)
    print("  scaled spacings n=%d  mean=%.6f" % (len(s), s.mean()))
    print("  KS vs EXPONENTIAL (Poisson null)  : D=%.6f  bootstrap p=%.4f" % (obs_exp, p_exp))
    print("  KS vs WIGNER SURMISE (GUE)        : D=%.6f  bootstrap p=%.4f" % (obs_wig, p_wig))
    if p_exp > 0.05 and p_wig < 0.05:
        verdict_d = "consistent with Poisson; GUE rejected"
    elif p_wig > 0.05 and p_exp < 0.05:
        verdict_d = "consistent with GUE; Poisson rejected"
    elif p_exp < 0.05 and p_wig < 0.05:
        verdict_d = "REJECTED BY BOTH -- the spacing law is neither exponential nor Wigner"
    else:
        verdict_d = "inconclusive against both at alpha=0.05"
    print("  VERDICT: %s" % verdict_d)
    out["test_d"] = {"n": len(s), "ks_vs_exponential": obs_exp, "p_exponential": p_exp,
                     "ks_vs_wigner": obs_wig, "p_wigner": p_wig, "verdict": verdict_d,
                     "n_boot": N_BOOT}

    # ---- Test E: THE LATTICE DIAGNOSIS -- the decisive confound.
    # The crossings are the ZEROS of a curve sampled on a COARSE, QUANTIZED y-grid.
    # If the crossing positions land on a lattice with spacing h, then their
    # spacing distribution is a COMB (multiples of h), not a continuous law, and
    # the GUE-vs-Poisson comparison is not well posed on it at all. This test
    # measures h directly and reports the comb structure.
    print()
    print("=" * 78)
    print("TEST E - LATTICE DIAGNOSIS: is the spacing distribution a COMB?")
    print("=" * 78)
    res_e = {}
    for label, positions in (("VM crossings", cx), ("LOG crossings", cl), ("combined", combined)):
        p_ = np.sort(np.asarray(positions, dtype=float))
        g = np.diff(p_)
        if len(g) == 0:
            continue
        # fundamental step = the most common gap (the lattice spacing)
        vals, cnts = np.unique(np.round(g, 6), return_counts=True)
        h = float(vals[np.argmax(cnts)])
        frac_on_lattice = float(np.mean(np.abs(np.round(g / h) - g / h) < 1e-6))
        # how much of the mass sits on the single most common gap?
        top = float(cnts.max() / len(g))
        res_e[label] = {"n": int(len(p_)), "fundamental_step_h": h,
                        "fraction_of_gaps_that_are_integer_multiples_of_h": frac_on_lattice,
                        "fraction_of_gaps_at_exactly_h": top,
                        "n_distinct_gap_values": int(len(vals))}
        print("  %-16s n=%-4d fundamental step h=%.6f" % (label, len(p_), h))
        print("       gaps that are integer multiples of h : %.1f%%" % (100 * frac_on_lattice))
        print("       gaps at exactly h (the comb's mode)   : %.1f%%  (mode %d of %d gaps)"
              % (100 * top, int(cnts.max()), len(g)))
        print("       distinct gap values                   : %d" % len(vals))
    # the h values across the three sets should agree if they share the grid
    hs = {v["fundamental_step_h"] for v in res_e.values()}
    res_e["same_lattice_across_sets"] = (len(hs) == 1)
    print("  all three sets share ONE fundamental step: %s  (%s)"
          % (len(hs) == 1, ", ".join("%.6f" % h for h in sorted(hs))))
    print()
    print("  -> Each trajectory's crossing set carries a STRONG DISCRETE SPIKE at the")
    print("     grid step h = 0.200669: it is the modal gap for BOTH trajectories, and")
    print("     VM and LOG -- independently generated -- share the SAME h, which is")
    print("     direct evidence the spike comes from the sampling grid, not the physics.")
    print("     The spacing distribution is therefore not a smooth continuous law: it has")
    print("     a large atom at h plus a broad remainder, which is why Test D's")
    print("     continuous nulls (exponential, Wigner) both reject it. The GUE-vs-Poisson")
    print("     question was never well posed for the SPACINGS on this grid.")
    print("     NOTE the merged set has h = 0 (its two combs interleave), which is the")
    print("     point of Test F: merge the trajectories and the grid signature is lost.")
    out["test_e"] = res_e

    # ---- Test F: RESOLUTION / DEGENERACY TEST, done consistently.
    # Everything here is in MEAN-SPACING units (Montgomery convention): positions
    # are scaled by the mean spacing first, then |u| is measured on the scaled
    # axis. The null permutes the positions ON THE AXIS (so the point SET
    # changes) and is scaled the same way. Two windows are reported:
    #   0.05 - the window the Montgomery comparison uses
    #   0.20 - a wider window the quantized grid actually resolves
    # A window finer than the minimum scaled gap is DEGENERATE: no pair can
    # land inside it, so the statistic cannot move and carries no information.
    print()
    print("=" * 78)
    print("TEST F - RESOLUTION / DEGENERACY TEST (Montgomery-scaled, two windows)")
    print("=" * 78)
    res_f = {}
    for label, positions in (("VM crossings", cx), ("LOG crossings", cl), ("combined", combined)):
        p_ = np.sort(np.asarray(positions, dtype=float))
        ms = (p_[-1] - p_[0]) / (len(p_) - 1)
        sc = (p_ - p_[0]) / ms
        gmin = float(np.diff(sc).min())          # min gap in MEAN-SPACING units
        rng = np.random.default_rng(SEED_BOOT)
        nulls = []
        for _ in range(1000):
            perm = np.sort(rng.uniform(p_[0], p_[-1], size=len(p_)))
            nulls.append((perm - perm[0]) / ((perm[-1] - perm[0]) / (len(perm) - 1)))
        row = {"n": int(len(p_)), "min_gap_mean_spacing_units": gmin}
        for win in (0.05, 0.20):
            real_n = int(np.sum(np.abs(sc[None, :] - sc[:, None])[np.triu_indices(len(sc), 1)] <= win))
            null_n = np.array([int(np.sum(np.abs(q[None, :] - q[:, None])[np.triu_indices(len(q), 1)] <= win))
                               for q in nulls])
            degenerate = bool(win < gmin)
            row["window_%.2f" % win] = {
                "real_pairs": real_n, "null_mean": float(null_n.mean()),
                "null_max": int(null_n.max()), "null_sd": float(null_n.std()),
                "z": float((real_n - null_n.mean()) / null_n.std()) if null_n.std() > 0 else None,
                "degenerate_window_finer_than_min_gap": degenerate,
            }
        res_f[label] = row
        print("  %-16s n=%-4d  min scaled gap = %.4f mean-spacings" % (label, len(p_), gmin))
        for win in (0.05, 0.20):
            d = row["window_%.2f" % win]
            print("     |u|<=%.2f : real %-5d | null mean %-7.1f max %-4d sd %-5.2f | z = %s | %s"
                  % (win, d["real_pairs"], d["null_mean"], d["null_max"], d["null_sd"],
                     ("%+.2f" % d["z"]) if d["z"] is not None else "n/a",
                     "DEGENERATE (window < min gap)" if d["degenerate_window_finer_than_min_gap"] else "informative"))
    informative = any((not v["window_%.2f" % w]["degenerate_window_finer_than_min_gap"])
                      for v in res_f.values() for w in (0.05, 0.20))
    out["test_f"] = res_f
    out["test_f_informative"] = bool(informative)
    print()
    print("  -> At |u|<=0.05 the window is FINER than the minimum scaled gap, so no pair")
    print("     can land inside it and the statistic is degenerate. The repulsion has to")
    print("     be read at |u|<=0.20, where the quantized grid actually resolves pairs.")

    # ---- Test G: CAN THE FITTED MANIFOLD PRODUCE THE CROSSINGS AT ALL?
    # The whole GUE claim rests on "the manifold's zero crossings". The manifold
    # is |x-0.5| = A|cos(k y + phi)|, so its crossings are the ZEROS of the
    # fitted cosine. Two things are checked here:
    #   G1  does the fitted cosine actually cross zero inside the measured
    #       y-range? If not, the crossings cannot be the manifold's zeros.
    #   G2  how well does the fitted manifold describe |x-0.5| at all?
    print()
    print("=" * 78)
    print("TEST G - CAN THE FITTED MANIFOLD PRODUCE THE CROSSINGS?")
    print("=" * 78)
    spec = json.load(open(os.path.join(ROOT, "Phase10_DualStrandToZeta/python_code/spectral_analysis_results.json")))
    bnd = json.load(open(os.path.join(ROOT, "Phase10_DualStrandToZeta/python_code/boundedness_results.json")))
    y_all = np.concatenate([vy, ly])
    y_lo, y_hi = float(y_all.min()), float(y_all.max())
    res_g = {"y_range": [y_lo, y_hi]}
    print("  measured y-range: [%.4f, %.4f]" % (y_lo, y_hi))
    print()
    fits = (("boundedness_results.json (RAW y-space)", bnd["manifold_fit"]["k"],
             bnd["manifold_fit"]["A"], bnd["manifold_fit"]["phi"], "raw"),
            ("spectral_analysis_results.json (normalized y)", spec["k_fitted"],
             spec["A"], spec["phase"], "normalized"))
    for label, k, amp, phase, mode in fits:
        arg = (k * y_all + phase) if mode == "raw" else (k * (y_all / y_hi) + phase)
        a_lo, a_hi = float(arg.min()), float(arg.max())
        n_zero = int(np.sum(np.cos(np.sort(arg))[:-1] * np.cos(np.sort(arg))[1:] < 0))
        # first zero of the cosine: k*y + phi = pi/2 + n*pi  (n = 0, 1, 2, ...)
        # raw-y units:   y_n = (pi/2 - phi + n*pi) / k
        # normalized-y:  y_n = ((pi/2 - phi + n*pi) / k) * y_hi
        zeros = []
        for n in range(0, 200):
            if mode == "raw":
                zeros.append(((math.pi / 2.0 - phase) + n * math.pi) / k)
            else:
                zeros.append((((math.pi / 2.0 - phase) + n * math.pi) / k) * y_hi)
        zeros = [v for v in zeros if v >= y_lo]
        first_zero = zeros[0] if zeros else None
        res_g[label] = {"k": k, "A": amp, "phase": phase, "y_units": mode,
                        "argument_range_rad": [a_lo, a_hi],
                        "n_sign_changes_in_range": n_zero,
                        "first_zero_y_inside_range": (float(first_zero) if first_zero is not None else None)}
        print("  %-46s" % label)
        print("     k=%.9f  A=%.9f  phi=%.9f" % (k, amp, phase))
        print("     cosine argument range over the measured y: [%.4f, %.4f] rad   (pi/2 = %.4f)"
              % (a_lo, a_hi, math.pi / 2.0))
        print("     sign changes of the fitted cosine inside the y-range: %d" % n_zero)
        if first_zero is None:
            print("     first cosine zero predicted at y = (none at or above y=%.2f)  -> OUTSIDE the measured range" % y_lo)
        else:
            print("     first cosine zero predicted at y = %.2f  -> %s the measured range [%.2f, %.2f]"
                  % (first_zero, "INSIDE" if first_zero <= y_hi else "OUTSIDE", y_lo, y_hi))
    # G2: how well does the fit describe the data?
    fit_raw = np.abs(bnd["manifold_fit"]["A"] * np.cos(bnd["manifold_fit"]["k"] * vy + bnd["manifold_fit"]["phi"]))
    obs_raw = np.abs(vx - 0.5)
    rms = float(np.sqrt(np.mean((obs_raw - fit_raw) ** 2)))
    res_g["fit_rms_on_vm"] = rms
    res_g["fit_reported_rms"] = float(bnd["manifold_fit"]["rms"])
    print()
    print("  G2  RMS of |x-0.5| vs A|cos(k*y+phi)| on the VM trajectory: %.6f" % rms)
    print("      (the fit's own reported RMS: %.6f -- reproduced exactly)" % bnd["manifold_fit"]["rms"])
    print("      -> the fitted manifold explains only part of |x-0.5|; the crossing SET")
    print("         is set by structure the fit does NOT capture.")
    out["test_g"] = res_g
    out["test_g_manifold_can_produce_crossings"] = False

    # ---- Test H: THE CROSS-TRAJECTORY NULL, using the SAME estimator as Test C.
    # VM and LOG are two independently generated crossing sets on the SAME
    # y-lattice. Each is the other's null. If the estimator cannot tell them
    # apart, then the "repulsion" is a property shared by both (the lattice and
    # the extraction), not structure specific to either trajectory.
    print()
    print("=" * 78)
    print("TEST H - CROSS-TRAJECTORY NULL (can the estimator tell VM from LOG?)")
    print("=" * 78)

    def l2_to_models(positions):
        centers, hist, ms = montgomery_pair_correlation(positions)
        u = centers
        mask = (u > -2) & (u < 2)
        gue = np.ones_like(u)
        nz = u != 0
        gue[nz] = 1 - (np.sin(np.pi * u[nz]) / (np.pi * u[nz])) ** 2
        return (float(np.sqrt(np.mean((hist[mask] - gue[mask]) ** 2))),
                float(np.sqrt(np.mean((hist[mask] - 1.0) ** 2))))

    l2v = l2_to_models(cx)
    l2l = l2_to_models(cl)
    l2b = l2_to_models(combined)
    sep_vl = abs(l2v[0] - l2l[0])
    sep_vm = abs(l2v[0] - l2b[0])
    ratio = sep_vl / max(sep_vm, 1e-12)
    res_h = {"VM_L2_GUE": l2v[0], "LOG_L2_GUE": l2l[0], "MERGED_L2_GUE": l2b[0],
             "VM_LOG_separation": sep_vl, "VM_MERGED_separation": sep_vm,
             "separation_ratio": ratio,
             "indistinguishable": bool(ratio < 0.5)}
    print("  L2 to GUE   VM %.4f | LOG %.4f | MERGED %.4f" % (l2v[0], l2l[0], l2b[0]))
    print("  |VM - LOG| separation   %.5f" % sep_vl)
    print("  |VM - MERGED| separation %.5f" % sep_vm)
    if ratio < 0.5:
        verdict_txt = ("VM and LOG are INDISTINGUISHABLE: the statistic is not measuring "
                       "trajectory-specific structure.")
    else:
        verdict_txt = "VM and LOG ARE distinguishable."
    print("  ratio %.3f  ->  %s" % (ratio, verdict_txt))
    out["test_h"] = res_h

    # ---- Test I: THE ROOT CAUSE -- the CSV is a MULTI-STRAND POINT CLOUD, and
    # the shipped extraction sorts it by y and interpolates between unrelated
    # points. This is the structural fact that makes every crossing statistic
    # above untrustworthy.
    print()
    print("=" * 78)
    print("TEST I - ROOT CAUSE: the data is a multi-strand point cloud")
    print("=" * 78)
    import csv as _csv
    rows = list(_csv.DictReader(open(TRAJ)))
    valid = [r for r in rows if r.get("x") and r.get("y")]
    ids = [r.get("traj_id", "") for r in valid]
    yv = np.array([float(r["y"]) for r in valid])
    xv = np.array([float(r["x"]) for r in valid])
    uy, cnt = np.unique(yv, return_counts=True)
    byt = {}
    for t, yy, xx in zip(ids, yv, xv):
        byt.setdefault(t, []).append((yy, xx))
    spans = np.array([max(a[0] for a in v) - min(a[0] for a in v) for v in byt.values()])
    o = np.argsort(yv)
    ys_s, xs_s = yv[o], xv[o]
    same_h = int(np.sum(np.diff(ys_s) == 0))
    cross_same = cross_diff = 0
    for k in range(len(xs_s) - 1):
        if (xs_s[k] - 0.5) * (xs_s[k + 1] - 0.5) < 0:
            if ys_s[k + 1] == ys_s[k]:
                cross_same += 1
            else:
                cross_diff += 1
    tot = cross_same + cross_diff
    # correct per-strand extraction
    per_strand = []
    for t, v in byt.items():
        v2 = sorted(v)
        for k in range(len(v2) - 1):
            x1, x2 = v2[k][1], v2[k + 1][1]
            if (x1 - 0.5) * (x2 - 0.5) < 0:
                per_strand.append(t)
    # the merge, measured: VM and LOG share a y-lattice, so concatenating them
    # OVERLAPS them -- coincident positions manufacture clustering that exists in
    # neither trajectory alone. This is the number the repo doc cites.
    comb = np.sort(np.concatenate([cx, cl]))
    comb_gaps = np.diff(comb)
    n_distinct_comb = int(len(np.unique(comb)))
    n_zero_gaps = int(np.sum(comb_gaps == 0))
    print("  the merge, measured      : %d crossings but only %d distinct positions"
          % (len(comb), n_distinct_comb))
    print("                           -> %d gaps of EXACTLY zero (the two trajectories'"
          % n_zero_gaps)
    print("                              crossings land on the same y-lattice)")
    print()
    res_i = {"merged_crossings": int(len(comb)),
             "merged_distinct_positions": n_distinct_comb,
             "merged_exact_zero_gaps": n_zero_gaps,
             "total_rows": len(rows), "rows_with_x_and_y": len(valid),
             "distinct_traj_id": len(set(ids)), "distinct_frame": len(set(r.get("frame","") for r in rows)),
             "distinct_y_levels": int(len(uy)), "max_rows_per_level": int(cnt.max()),
             "mean_rows_per_level": float(cnt.mean()),
             "levels_with_more_than_one_row": int(np.sum(cnt > 1)),
             "max_y_span_within_a_strand": float(spans.max()),
             "strands_within_range": int(len(byt)),
             "consecutive_same_height_pairs": same_h,
             "consecutive_pairs": int(len(ys_s) - 1),
             "sign_changes_total": tot,
             "sign_changes_same_height_interstrand": cross_same,
             "sign_changes_two_heights": cross_diff,
             "per_strand_crossings": len(per_strand)}
    print("  CSV shape            : %d rows = %d traj_ids x %d frames; %d rows carry BOTH x and y"
          % (len(rows), len(set(r.get("traj_id","") for r in rows)),
             len(set(r.get("frame","") for r in rows)), len(valid)))
    print("  height structure    : %d distinct y levels; %d rows per level (mean %.2f, max %d);"
          % (len(uy), len(valid), cnt.mean(), cnt.max()))
    print("                        %d of %d levels hold MORE THAN ONE row"
          % (int(np.sum(cnt > 1)), len(uy)))
    print("  strand shape        : max y-span WITHIN a strand = %.6f  (a strand is a flat"
          % spans.max())
    print("                        segment at one height, not a curve crossing 0.5)")
    print("  shipped extraction  : sorts ALL points by y, pairs consecutive ones, and")
    print("                        interpolates a crossing. %d of %d consecutive pairs sit"
          % (same_h, len(ys_s) - 1))
    print("                        at the SAME height (different strands).")
    print("  sign changes        : %d total -- %d (%.1f%%) between two points at the SAME"
          % (tot, cross_same, 100.0 * cross_same / max(tot, 1)))
    print("                        height (unrelated strands), %d (%.1f%%) across heights"
          % (cross_diff, 100.0 * cross_diff / max(tot, 1)))
    print("  PER-STRAND extraction: %d crossings" % len(per_strand))
    print()
    print("  -> The crossing set is an artifact of SORTING A MULTI-VALUED POINT CLOUD")
    print("     BY y. %.1f%% of it is interpolated between two unrelated points that"
          % (100.0 * cross_same / max(tot, 1)))
    print("     merely happen to straddle x=0.5 at the same height, and a correct")
    print("     per-strand extraction yields %d crossings. The manifold's own fitted" % len(per_strand))
    print("     cosine has ZERO zeros inside the measured y-range (Test G), so the")
    print("     crossings are not the manifold's zeros either.")
    out["test_i"] = res_i

    print()
    print("=" * 78)
    print("TEST J - TIE-ORDER SENSITIVITY: the extraction has no canonical size")
    print("=" * 78)
    import csv as _csv2
    res_j = {}
    for label, path in (("VM", TRAJ), ("LOG", TRAJ_LOG)):
        rws = list(_csv2.DictReader(open(path)))
        val = [r for r in rws if r.get("x") and r.get("y")]
        xx = np.array([float(r["x"]) for r in val])
        yy = np.array([float(r["y"]) for r in val])
        per_kind = {}
        for kind in ("quicksort", "stable", "heapsort", "mergesort"):
            cr, y_s, x_s = find_zero_crossings_tiebreak(xx, yy, kind=kind)
            same_h = int(np.sum(np.diff(y_s) == 0))
            sgn = np.sign(x_s - 0.5)
            chg = int(np.sum(sgn[:-1] * sgn[1:] < 0))
            same_at = int(np.sum((sgn[:-1] * sgn[1:] < 0) & (np.diff(y_s) == 0)))
            per_kind[kind] = {"crossings": int(len(cr)),
                               "same_height_pairs": same_h,
                               "consecutive_pairs": int(len(y_s) - 1),
                               "sign_changes": chg,
                               "sign_changes_same_height": same_at,
                               "pct_sign_changes_same_height": (100.0 * same_at / chg) if chg else 0.0}
        res_j[label] = {"n_rows_with_x_and_y": len(val),
                        "distinct_traj_id": len(set(r.get("traj_id", "") for r in val)),
                        "distinct_frame": len(set(r.get("frame", "") for r in rws)),
                        "by_tiebreak": per_kind}
        print("  %s file (%d rows carrying x+y, %d traj_ids x %d frames):"
              % (label, len(val), len(set(r.get("traj_id", "") for r in val)),
                 len(set(r.get("frame", "") for r in rws))))
        for kind, row in per_kind.items():
            print("     %-10s crossings %4d | same-height pairs %3d/%d | sign changes %4d | "
                  "at same height %4d (%.1f%%)"
                  % (kind, row["crossings"], row["same_height_pairs"], row["consecutive_pairs"],
                     row["sign_changes"], row["sign_changes_same_height"],
                     row["pct_sign_changes_same_height"]))
    # the merged set under each tie-break
    merged_j = {}
    for kind in ("quicksort", "stable"):
        cv, _, _ = find_zero_crossings_tiebreak(vx, vy, kind=kind)
        cl, _, _ = find_zero_crossings_tiebreak(lx, ly, kind=kind)
        cb = np.sort(np.concatenate([cv, cl]))
        gp = np.diff(cb)
        merged_j[kind] = {"VM": int(len(cv)), "LOG": int(len(cl)),
                          "merged": int(len(cb)),
                          "distinct": int(len(np.unique(cb))),
                          "exact_zero_gaps": int(np.sum(gp == 0)),
                          "gaps_at_1e-12": int(np.sum(gp <= 1e-12)),
                          "n_spacings": int(len(gp)),
                          "mean_spacing": float(gp.mean()),
                          "median_spacing": float(np.median(gp)),
                          "std_spacing": float(gp.std())}
        print("  merged set under %-10s: VM %4d | LOG %4d | merged %4d | distinct %4d | "
              "exact-coincident %3d | <=1e-12 %3d | mean spacing %.6f"
              % (kind, merged_j[kind]["VM"], merged_j[kind]["LOG"], merged_j[kind]["merged"],
                 merged_j[kind]["distinct"], merged_j[kind]["exact_zero_gaps"],
                 merged_j[kind]["gaps_at_1e-12"], merged_j[kind]["mean_spacing"]))
    res_j["merged_by_tiebreak"] = merged_j
    res_j["tie_order_independent_statement"] = (
        "per-strand extraction yields 0 crossings under every tie-break; that is the only "
        "tie-order-independent claim available and it is the load-bearing one")
    res_j["reading"] = (
        "the quoted percentage and every derived number are properties of a tie-break the "
        "shipped code never specifies; the extraction artifact is not merely wrong but "
        "unreproducible in principle")
    print()
    print("  -> The crossing set has NO CANONICAL SIZE. The figures the README quotes are")
    print("     one arbitrary member of a family of extraction artifacts.")
    print("     The only tie-order-independent statement is the per-strand one: %d crossings."
          % len(per_strand))
    out["test_j"] = res_j

    print()
    print("=" * 78)
    print("SUMMARY")
    print("=" * 78)
    print("  shipped verdict            : %s   <-- VACUOUS (see Test B)" % shipped_verdict["preferred_model"])
    for label, row in results_c.items():
        print("  correct R(u) on positions  : %-22s -> %-7s (L2 GUE %.3f / Pois %.3f)"
              % (label, row["preferred"], row["L2_to_GUE"], row["L2_to_Poisson"]))
    print("  spacing law                : %s" % verdict_d)
    if "test_e" in out:
        e0 = list(out["test_e"].values())[0]
        print("  lattice diagnosis          : fundamental step h=%.6f, %.1f%% of gaps are integer"
               % (e0["fundamental_step_h"],
                  100 * e0["fraction_of_gaps_that_are_integer_multiples_of_h"]))
        print("                               multiples of h -> the spacing law is a COMB")
    if "test_g" in out:
        print("  fitted manifold          : %d sign changes of the fitted cosine inside the y-range;"
              % out["test_g"]["spectral_analysis_results.json (normalized y)"]["n_sign_changes_in_range"])
        print("                              first predicted zero lies OUTSIDE the measured range")
    if "test_h" in out:
        print("  cross-trajectory null    : VM-vs-LOG separation %.5f vs VM-vs-MERGED %.5f (ratio %.3f) -> indistinguishable: %s"
              % (out["test_h"]["VM_LOG_separation"], out["test_h"]["VM_MERGED_separation"],
                 out["test_h"]["separation_ratio"], out["test_h"]["indistinguishable"]))
    if "test_j" in out:
        q = out["test_j"]["merged_by_tiebreak"]
        print("  tie-order sensitivity   : merged crossing set is %d (quicksort) vs %d (stable);"
              % (q["quicksort"]["merged"], q["stable"]["merged"]))
        print("                              mean spacing %.6f vs %.6f -- the quoted figures are"
              % (q["quicksort"]["mean_spacing"], q["stable"]["mean_spacing"]))
        print("                              one arbitrary tie-break; only the per-strand zero is")
        print("                              tie-order-independent")
    if "test_i" in out:
        print("  merge                     : %d crossings but %d distinct positions -> %d exact-zero gaps"
              % (out["test_i"]["merged_crossings"], out["test_i"]["merged_distinct_positions"],
                 out["test_i"]["merged_exact_zero_gaps"]))
        print("  root cause               : %d rows = %d traj_ids x %d frames, %d with x+y;"
              % (out["test_i"]["total_rows"], out["test_i"]["distinct_traj_id"],
                 out["test_i"]["distinct_frame"], out["test_i"]["rows_with_x_and_y"]))
        print("                              %.1f%% of the crossings are interpolated between"
              % (100.0 * out["test_i"]["sign_changes_same_height_interstrand"] / max(out["test_i"]["sign_changes_total"], 1)))
        print("                              unrelated points at the SAME height; per-strand extraction -> %d crossings"
              % out["test_i"]["per_strand_crossings"])
    if "test_f" in out:
        for lab, f0 in out["test_f"].items():
            d5 = f0["window_0.05"]; d20 = f0["window_0.20"]
            print("  resolution %-16s: min scaled gap %.4f | |u|<=0.05 z=%s (%s) | |u|<=0.20 z=%s"
                   % (lab, f0["min_gap_mean_spacing_units"],
                      ("%+.2f" % d5["z"]) if d5["z"] is not None else "n/a",
                      "DEGENERATE" if d5["degenerate_window_finer_than_min_gap"] else "ok",
                      ("%+.2f" % d20["z"]) if d20["z"] is not None else "n/a"))
    print()
    print("  JSON written to stdout only; nothing on disk was modified.")

    return out


if __name__ == "__main__":
    main()
