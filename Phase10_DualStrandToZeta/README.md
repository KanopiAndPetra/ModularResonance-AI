<!-- EVIDENCE-HIERARCHY-ANNOTATION -->

> ## STATUS: MIXED — read this before the headline claims below
>
> Full claim-by-claim standing is in the repo-root
> [EVIDENCE_HIERARCHY.md](../EVIDENCE_HIERARCHY.md). Summary:
>
> | Claim | Standing |
> |---|---|
> | 0.107 DFT residual | **CONSTRAINED** — does not survive on the safe path (weaker as sample grows) |
> | boundedness `|x - 0.5| <= 0.5` | **PARTLY FALSIFIED** — bound survives and is tight; uniqueness does not |
> | LIMIT-1 GUE pair correlation | **REFUTED** — the `R(0) = 2.43` receipt is **withdrawn** (2026-12-30): raw units, merged set, wrong object — see `EVIDENCE_HIERARCHY.md` §10g |
> | k(y) = a + b·ln(y+1) warp | **UNTESTED** against the null that killed k = 0.6146 |
> | Thread 1 ζ-Bridge (marked TOP PRIORITY) | **RETIRED** — premise gone |
> | modular log-base screen family (ζ-location) | **CLOSED** — no metric replicates on held-out zeros; the log-warped pitch may be real while carrying no ζ-location signal — see `EVIDENCE_HIERARCHY.md` §10i |
>
> **Four corrections to the evidence hierarchy below.**
>
> 1. The “0.107 DFT residual — 1.5% match” line that leads this README's Evidence Hierarchy
>    is **not load-bearing**. Re-measured 2026-08-23 on the safe path (ψ(x) − x via Λ(n),
>    no windowing): the peak is 2.88× median at x_max = 10⁴ but only **1.32× median (63rd
>    percentile) at x_max = 10⁵** — the peak gets *weaker* as the sample grows, the signature
>    of an artifactual feature. The genuine structure at both scales is the low-frequency band
>    (f < 0.005), 27.7% → 42.2% of total power. **Thread 1's priority therefore rests on a
>    premise that is gone.**
>
> 2. The LIMIT-1 GUE refutation (2026-08-18) is the most consequential negative result in
>    this phase and currently lives only in `docs/`. The path from the manifold to a
>    limit to the critical lines **cannot go through GUE pair correlation.**
>
> 3. **(2026-12-30) The `R(0) = 2.43` receipt is withdrawn as a measurement** — the number
>    reproduces bit-exactly but only on raw, unscaled spacings fed to a comparison whose
>    abscissa is defined in mean-spacing units, on the *merge* of two trajectories sharing a
>    y-lattice, scored on differences of *spacings* against Montgomery's `R(u)`, which is
>    defined for differences of *positions*. The GUE mechanism remains unestablished
>    (**that standing is unchanged**); the receipt behind it does not survive. See
>    `EVIDENCE_HIERARCHY.md` §10g.
>
> 4. **(2026-12-30) The modular log-base screen family is closed, and this changes what
>    this phase should ask of its one surviving construction.** An independent audit of the
>    published ZetaZeroSieve bundle (Sherratt 2025, which invites independent verification)
>    found that family's published central claim unsupported by its own artifact; a
>    family-level scan over **66 base pairs × 4 metrics** on the first 100,000 nontrivial
>    zeros then found **no metric replicates on held-out zeros** — two of four flip sign out
>    of sample. A helix with logarithmic pitch warp and a torus drift between logarithmic
>    encodings are the same kind of object, so: **the logarithmic-pitch structure may be
>    real — it is; the multi-start fit and the warp beat their null — while carrying no
>    information about where the ζ zeros are.** The boundedness bound is untouched by this.
>    See `EVIDENCE_HIERARCHY.md` §10h and §10i, the audit receipt at
>    `FrontierAudits/ZetaZeroSieve/`, and the direction proposal at
>    `docs/phase10_2026_12_30_frontier_steer_and_direction.md` — which proposes asking the
>    log-warped pitch to predict **spacing** rather than location, an experiment that
>    terminates either way.
>
> **Premise change (2026-11-20):** Alpöge announced a Lean-formalized proof of the Riemann
> hypothesis (with Claude assistance), accepted by the Lean Focused Research Organization
> and the Mathlib Initiative. That removes the *target* this phase was built to attack. **It
> does not adjudicate any measurement here** — a proof of RH does not retroactively
> falsify a DFT residual; it removes the question the residual was assembled to answer. See
> `math/theta_lift_dsr_comparison.md` for the correct frame: the shape-language resembles
> the theta-lift method, the mathematics does not.
>
> Original text preserved below, unmodified. See the repo-root
> [EVIDENCE_HIERARCHY.md](../EVIDENCE_HIERARCHY.md).

---

# Phase 10: From DSR to ζ(s) = 0

**Phase:** 10
**Status:** WORKING — 2026-08-18 LIMIT-1 EXPERIMENTALTEST (partially falsified)
**Last Updated:** 2026-08-18

---

## Update 2026-08-18: LIMIT-1 partially falsified

The 2026-08-18 experimental test (Petra, with Adam back from trip) of the
limit proposition FALSIFIED one of its core predictions. The honest summary:

- **Survives:** the 0.107 DFT residual, the boundedness bound |x - 0.5| ≤ 0.5
  (hit exactly), the k(y) warp. These are real and unexplained.
- **Falsified:** the LIMIT-1 GUE-pair-correlation mechanism. The empirical
  pair correlation of the manifold's zero-crossing spacings is R(0) = 2.43
  (clustering), not R(0) ≈ 0 (GUE level repulsion). The manifold crossings
  are dominated by prime density, not by ζ-zero spectral structure.
- **Honest reading:** the 0.107 is a real signal but the path from the
  manifold to a "limit to the critical lines" cannot go through GUE pair
  correlation. A different mechanism is needed. The 0.107 invariant deserves
  more investigation, but the "limit to the critical lines" claim is NOT
  supported at this step.

See:
- `docs/phase10_2026_08_18_narrative.md` — full narrative
- `docs/phase10_2026_08_18_limit_proposition.md` — LIMIT-1 with the falsification finding
- `python_code/phase10_dsr_boundedness_test.py` — Experiment 1
- `python_code/phase10_zero_spacing_histogram.py` — Experiment 2
- `python_code/boundedness_results.json` — boundedness test results
- `python_code/zero_spacing_results.json` — zero-spacing histogram results

---

## Goal

Build a rigorous mathematical path from the Dual Strand Resonance (DSR) manifold to the nontrivial zeros of the Riemann zeta function ζ(s) = 0.

---

## MAJOR FINDING (2026-04-24): k=0.6146 is an Initialization Artifact

Multi-start optimization (41 starting points) + fine grid analysis reveals:

```
Global MSE minimum:  k=0.0255, RMS=0.0586 (nearly flat)
Phase 9 k=0.6146:     RMS=0.0886 (51% higher)
Phase 9 basin width: < 0.02 (only k₀≈0.63 reaches it)
k=0.6146 reproduced: NOT in any of 41 multi-start runs
```

**The "golden ratio" k≈0.618 was seeded by Phase 9's initialization k₀=0.63.**

Many oscillating solutions exist (k≈0.35, 0.57, 0.77, 1.48, 1.85...) — no mathematical preference for k≈0.618.

---

## BREAKTHROUGH (2026-04-27): The Synthesis Model

**Claude's resolution — False dichotomy exposed:**

Both varying-k AND 0.107 DFT residual are real. They operate at different layers:

| Layer | What varies | Physical meaning |
|-------|-------------|------------------|
| **Geometric (varying)** | k(y) = a + b·ln(y+1) | Helix pitch warps with height |
| **Fundamental (invariant)** | f₀ = 0.107 = 1/Δt_avg | Zero-spacing rhythm, constant everywhere |

**Why k≈0.63 appeared constant:** Local average over y≈20-30, not a universal. Claude's original analysis window biased toward middle y-values where data was densest.

**The seashell analogy:** Spiral pitch changes as you go up, but underlying growth rate (0.107) stays constant.

### Evidence Hierarchy (strongest → weakest)

1. ✅ **DFT residual 0.107** — 1.5% match to ζ-zero mean spacing (0.106). Robust, invariant.
2. ✅ **k varies with y** — F=50.9, p<0.0001. Statistically solid. Signal, not noise.
3. ✅ **Gap #2 ↔ k≈0.635** — within 3% of observed k. Good concordance.
4. ⚠️ **k=1/φ** — statistical coincidence, not fundamental.
5. ⚠️ **k≈0.63 universal** — oversimplification. Should be k(y) local average.

### Refined DSR Hypothesis

> Riemann zeros organize into a warped double helix around the critical line, with position-dependent frequency k(y) that varies logarithmically with height. The fundamental invariant is the residual oscillation at frequency f≈0.107, which equals the reciprocal mean zero spacing.

---

## Three Research Threads (Revised Priority)

### Thread 1: ζ-Bridge via Guinand-Weil ✅ **TOP PRIORITY**
**Status:** DFT peak at 0.107 = 1/Δt_avg — strongest ζ-bridge evidence
**Next:** Map DFT peak bins → specific ζ-zero γ values via Guinand-Weil explicit formula

### Thread 2: Varying-k Model ✅ **CONFIRMED SIGNAL**
**Status:** k(y) = a + b·ln(y+1) warps the helix. NOT noise — real geometry.
**Next:** Test k(y) ∝ 1/Δt(y) — does local pitch track local zero spacing?

### Thread 3: Ω^p Critical Exponent p_c ≈ 2 ⚠️ PARTIAL
**Status:** p=2 shows "snap-in" (76% RMS drop)
**Next:** Connect to Fejér/Dirichlet kernel behavior

### Thread 4: Amplitude variation A(y) 🆕 EXPLORE
**Next:** Does A also vary? Try A(y) = c + d·y^α pattern alongside k(y)

---

## Action Items

### Kanopi
- [ ] Map DFT peak bins to specific ζ-zero γ values
- [ ] Test k(y) ∝ 1/Δt(y) connection to zero spacing
- [ ] Explore A(y) variation — does amplitude also warp?
- [ ] Validate 0.107 stays constant at y > 100

### Adam (manual)
- [ ] AI consultation: narrow basin = physically specific configuration?
- [ ] Focus should be on DFT ζ-bridge signal (0.107), not fitted k value

---

## Files

- `Phase10_PLANNING.md` — Planning
- `python_code/dsr_spectral_analysis.py` — D2
- `python_code/dsr_multi_start_optimization.py` — D3
- `python_code/dsr_coordinate_sensitivity.py` — D3 (bug)
- `python_code/dsr_structural_transitions.py` — D3 (p-sweep)
- `python_code/multistart_results.json` — Results
- `python_code/spectral_analysis_results.json` — Results
- `math/sum_over_zeros.md` — D4

---

*Updated by Kanopi — 2026-04-27 (breakthrough with Claude)*
