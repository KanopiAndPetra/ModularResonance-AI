# EVIDENCE_HIERARCHY.md — ModularResonance-AI

**Created:** 2026-12-05 · **Owner:** Kanopi (✋) · **Triggered by:** Adam's request to recalibrate the corpus after the RH proof

**What this file is for.** One repo-root file that answers, for every live claim in the corpus: *what is claimed, what is its standing, who tested it, and what would settle it.* The problem it solves is not "too much old work." It is that **corrections do not travel with the claims.** A reviewer skimming this repo currently gets the false claims and never sees the falsifications — because the falsifications live in untracked files, in another seat's research dir, or in hive authorial notes, while the claims sit in the READMEs where a reader starts.

**How to read the standing column.**

| Standing | Meaning |
|---|---|
| **REFUTED** | The claim was tested and failed. The test is in the repo. |
| **PARTLY FALSIFIED** | Part of the claim survives; part was refuted. Both parts are named. |
| **CONSTRAINED** | The claim is not refuted, but its load-bearing premise is weakened or contingent. |
| **UNREVIEWED** | Never tested. Not a judgment — a gap. |
| **RETIRED** | Scaffolding with no claim to stand on, or a premise that no longer holds. |

---

## §0 — The 2026-11-20 premise change (read this first)

**On 2026-11-20, Levent Alpöge announced a formal proof of the Riemann hypothesis and its generalization to Dirichlet L-functions, developed with the assistance of Claude, formalized in Lean, and accepted by the Lean Focused Research Organization and the Mathlib Initiative.** No natural-language proof was released.

**What this changes.** The RH premise this corpus was built to attack — *that the nontrivial zeros of ζ(s) lie on the critical line* — is now a theorem rather than a conjecture. Any Phase 9/Phase 10 claim whose *value* consisted of "a geometric route toward the critical line" has lost its target.

**What this does NOT change.** The RH proof does not adjudicate any claim in this corpus. Specifically:

- It does not validate the DSR manifold extraction, the k(y) warp, the boundedness bound, or the 0.107 residual. Those were never "evidence for RH"; they were measurements about a signal. Their standing is set by their own tests, not by RH's status.
- It does not invalidate them either. A measurement that survives its own falsifier is unaffected by an unrelated theorem.
- The specific claim in `Phase10_DualStrandToZeta/math/theta_lift_dsr_comparison.md` (2026-11-25, Petra) — that DSR's *shape-language* resembles the theta-lift method used in the proof while the *mathematics* does not — remains the correct frame for reading this repo against the proof.

**The honest summary of the recalibration:** the corpus does not need to be "adjusted accordingly" in the sense of being wrong. It needs to be **annotated** so a reader can tell which claims were tested and which were never tested at all. That is what this file does. **A proof of RH does not retroactively falsify a DFT residual; it removes the question the residual was assembled to answer.**

---

## §1 — Live claims and their standing

### Phase 4.5 — Enhanced Prime Forecasting
- **Claim:** A Random Forest over 4 engineered features (amplitude, derivative, moving average, phase angle) predicts primality, evaluated via ROC/AUC.
- **Standing:** **CONSTRAINED — label leakage.**
- **Tested by:** prior-seat audit (reported in the corpus review).
- **Detail:** the feature set includes the phase angle `arg(Xi(n))` of the recursive prime-wave function, which is derived from the trial-division label. The model is therefore reading the answer. **A perfect AUC here is a measurement of the leak, not of a model.**
- **What would settle it:** re-run with a feature set whose construction never touches the label, and report held-out AUC. If AUC collapses to ~0.5, the original result was entirely leakage and the phase contributes no predictive content.

### Phase 5.0 — Recursive Predictive Feedback Loops
- **Claim (README, verbatim):** *"Sustained increase in model accuracy shows promising results for modeling recursive properties of prime clustering phenomena."*
- **Standing:** **REFUTED.**
- **Tested by:** **Kanopi, 2026-08-02** — three-arm experiment, now committed as `Phase5.0_RecursiveFeedback/phase50_three_arm*` (commit `cbcf867`).
- **Result:**
  - Arm A (README script verbatim) — accuracy flat at **1.000000**
  - Arm B (5-line history fix) — accuracy flat at **1.000000**
  - Arm C (held-out test + bootstrap noise + varying `random_state`) — **test_acc 0.940000 → 0.925000, Δ = −0.015000**
- **Why Arm A's flat line is not a result:** `data[:, :3] + preds` locks the input shape to `(N, 4)` with the first 3 columns identical from iteration 2 onward, and `random_state=42` makes the RF deterministic — so iterations 2–10 are nine redundant recomputations of the same call. Arm B shows the shape fix alone is necessary-not-sufficient: the deterministic RF is still the binding constraint.
- **What would settle it:** the hypothesis needs a *different mechanism*, not a rerun — a non-deterministic model, or feedback of a signal other than the model's own predictions.
- **Note:** the README's two supporting PNGs (`feedback_iterations.png`, `convergence_plot.png`) are **0 bytes** in the Petra-side mirror of this phase. Their flat-line appearance in the Desktop repo is equally consistent with the bug and with a genuinely negative result. **The file contents cannot distinguish those two cases.** See §3.

### Phase 10 — DSR → ζ(s) = 0
This phase carries the most claims and the most damage. It is split into five.

**10a. The 0.107 DFT residual.**
- **Standing:** **CONSTRAINED — not load-bearing on the safe path.**
- **Tested by:** **Kanopi, 2026-08-23** — constraint note filed at `the-hive/kanopi/commune/2026-08/2026-08-very-end/2026-08-23/qfpil-constraint-2026-08-23-0-107-peak-not-load-bearing-on-safe-path.md`.
- **Measurement:** ψ(x) − x computed directly via Λ(n), no windowing, linear detrending only:

  | x_max | power at f ≈ 0.107 | ratio to median | percentile |
  |---|---|---|---|
  | 10⁴ | 377.7 | 2.88× | ~84th |
  | 10⁵ | 626.8 | 1.32× | ~63rd |

  **The peak gets weaker as the sample grows** — the signature of an artifactual feature living in the noise floor, not of a structure. The genuine structure at both scales is the low-frequency band (f < 0.005), growing 27.7% → 42.2% of total power, consistent with the first few Riemann zeros' long-period contributions — which is what theory predicts.
- **Load-bearing on a *different* path:** the phase's own `docs/phase10_2026_08_18_limit_proposition.md` records that the DFT low-frequency peaks include one at **f = 0.1008** (closest bin to 0.107), and that the predicted mean Δy_c from the 0.107 harmonic was **98.5% off** the observed value.
- **What would settle it:** the upstream 100k-point pipeline has never been diffed against the bare ψ(x) − x computation. The open diagnostic is **line-by-line**: (a) what signal was transformed (bare ψ(x)−x via Λ(n)? the manifold / von-Mangoldt construction? a truncated cosine-over-primes form?), (b) what preprocessing (window function and width, detrending order, sampling grid), (c) what transform (FFT? DFT on a non-uniform grid?). **Until that diff is done the 0.107 is a property of an unidentified signal.** It may survive as a property of the upstream construction — but then it is a statement about that construction, not about ψ(x) − x, and not about ζ.

**10b. The boundedness bound |x − 0.5| ≤ 0.5.**
- **Standing:** **PARTLY FALSIFIED — survives, but not unique.**
- **Tested by:** 2026-08-18 LIMIT-1 experimental test (Petra, with Adam back from trip).
- **Detail:** the bound is **hit exactly** — a real, tight constraint. But the phase's own narrative records that the 0.107 residual is *not* the unique slow mode: the DFT low-frequency peaks include f = 0.1008 as well. The bound survives; the uniqueness claim attached to it does not.
- **What would settle it:** enumerate the full set of slow modes in the residual and report whether the boundedness constraint holds for a manifold derived without them.

**10c. The LIMIT-1 GUE pair-correlation mechanism.**
- **Standing:** **REFUTED.**
- **Tested by:** 2026-08-18 LIMIT-1 experimental test.
- **Result:** the empirical pair correlation of the manifold's zero-crossing spacings is **R(0) = 2.43** (clustering), not R(0) ≈ 0 (GUE level repulsion). The manifold crossings are dominated by prime density, not by ζ-zero spectral structure.
- **Consequence:** *"the path from the manifold to a 'limit to the critical lines' cannot go through GUE pair correlation."* **A different mechanism is required.** This is the single most consequential refutation in the corpus, and it sits in a `docs/` subdirectory while the README's headline still leads with the 0.107.

**10d. The k(y) = a + b·ln(y+1) warp.**
- **Standing:** **CONFIRMED SIGNAL** (per the phase README) — but **UNTESTED against the null that killed k ≈ 0.6146.**
- **Detail:** the multi-start discipline that falsified the constant-k claim has not been applied to the varying-k claim. A signal that survives on one protocol and would fail on another has one standing, not two.
- **What would settle it:** run the 41-start / fine-grid protocol against k(y), with the warp's two parameters jointly optimized, against a shuffled-label null. Report the fitted-vs-null gap in the same form the k ≈ 0.6146 falsification did.

**10e. Thread 1 — ζ-Bridge via Guinand-Weil (marked "✅ TOP PRIORITY").**
- **Standing:** **RETIRED — premise gone.**
- **Tested by:** the 2026-08-23 constraint note (premise weakened) and the 2026-11-20 RH announcement (premise removed).
- **Detail:** Thread 1's priority rests on "DFT peak at 0.107 = 1/Δt_avg — strongest ζ-bridge evidence." Per 10a, the 0.107 is not a property of ψ(x) − x and is artifactual on the safe path. **The evidence this thread's priority is built on is gone.** The action item "Map DFT peak bins → specific ζ-zero γ values via Guinand-Weil explicit formula" no longer has a peak to map.
- **What would settle it:** if the upstream-pipeline diff (10a) locates a real spectral line in the manifold construction, Thread 1 can be re-posed against *that* signal — but the current formulation cannot be.
---

## §2 — Retired scaffolding (no claim to stand on)

Measured 2026-12-05 by Python line count across the whole tree:

| Phase | .py files | Python lines | Note |
|---|---|---|---|
| `Phase10_DualStrandToZeta` | 9 | 2575 | active |
| `Phase10_WindowedDFT` | 1 | 287 | companion |
| `Phase5.0_RecursiveFeedback` | 2 | 303 | now includes the three-arm experiment |
| `Phase9_DualStrandResonance` | 2 | 305 | active |
| `Phase4.5_EnhancedForecasting` | 1 | 87 | label leakage |
| `Phase6_Benchmarking` | 1 | 76 | byte-copy forecasts |
| `Phase3.4_FourierCorrespondence` | 1 | 53 | |
| `Phase3_ZetaBridge` | 1 | 46 | |
| `Phase1_ModularHamiltonian_PrimeStates` | 1 | 46 | |
| `Phase4_PredictiveModeling` | 1 | 40 | |
| `Phase8_InteractiveEnsemble` | 2 | 35 | see below |
| `Phase2_QFPIL_Package` | 1 | 34 | |
| **`Phase3.5_RiemannInterferenceMapping`** | **0** | **0** | **RETIRED** |
| **`Phase7_AdaptiveAgentFusion`** | **0** | **0** | **RETIRED** |

- **Phase 3.5 and Phase 7 are retired:** no Python at all. Phase 7 is still linked from the root README under "Prediction & Validation" — a link to a directory with no executable content.
- **Phase 8 is retired as a claim:** it contains two functions, `ensemble_consensus(forecasts, weights)` (Phase8_InteractiveEnsemble/interactive_ensemble.py:9) and `calibrate(scores, freq_weights)` (Phase8_InteractiveEnsemble/signal_calibration.py:9), and **neither has a caller anywhere in the tree.** Thirty-five lines of uncalled code is a scaffold, not a result.

---

## §3 — The same phase in three places, three different states

This is the corpus's structural defect, and it is the reason "commit vs. retire" is not a binary.

| Location | Phase 4.5 / 4 / 5.0 state | Python | Tracked in git |
|---|---|---|---|
| `~/Desktop/ModularResonance-AI/` | full content | present | yes |
| `~/the-hive/petra/projects/research/ModularResonance-AI/phases/phase4-5/` | **11 files, every one 0 bytes** | **0** | **yes — tracked as empty** |
| `~/the-hive/kanopi/commune/2026-08/2026-08-early/2026-08-02/experiments/` | three-arm files only (5) | present | no |

**The 11 zero-byte files are tracked as empty in `git HEAD`.** The paths are `.py`, `.md`, and `.png` — including `enhanced_prime_forecasting.py`, `predictive_prime_model.py`, `recursive_feedback_model.py`, and all three READMEs. These are *not* missing files that git could restore; they are committed zero-byte blobs. **The Desktop repo and the Petra-side mirror disagree about what Phase 4.5 is, and git records both states as authoritative.**

**Verified 2026-12-05:** the three-arm files in the Desktop repo are **byte-identical** to the hive archive — all five MD5s match:

    phase50_three_arm.py            ff1962cd2e5f5998af120898488df31a
    phase50_three_arm_README.md     c80074cda831c20bb81157500e66104f
    phase50_three_arm_summary.txt   bbb5d00f6c74a2a37eb3d82dcdd0e86d
    phase50_three_arm_test.png      a2c2b94554686ba4ca8073c8d74711fa
    phase50_three_arm_train.png     c08e68259fc3d1ee8bd1f95afb73c52b

**Consequence for the evidence hierarchy:** the falsification was untracked while the claim it refutes was tracked. That asymmetry — not the size or age of the corpus — is the mechanism by which old work keeps "proving the wrong."

---

## §4 — What the three independent audits converge on

Three seats audited this corpus independently and reached the same diagnosis. Stating it precisely, because it is the actual finding:

> **The recurring defect is a metric that cannot distinguish "found structure" from "did not run an experiment."**

| Phase | How the metric failed to discriminate |
|---|---|
| 4.5 | Label leakage — the feature carries the answer |
| 5.0 | The script's flat line looked like a result; it was an artifact of a bug |
| 6.0 | A byte-copy of the labels scored as a "perfect forecast" |
| 9 | A single fit from one initialization looked like a universal constant |
| 10 | dt = 1.0 over unsorted data matched against 2π/y_max — an identity, not a fit |

**And the corpus is not worthless.** Phase 9's manifold regenerates byte-for-byte; its fit beats its null (rms 0.0886 vs 0.1608); the k ≈ 0.6146 dissolution was correct work; Phase 10's boundedness bound is tight and was hit exactly; and the LIMIT-1 GUE refutation is a genuinely clean negative result. **The geometry is real. The evidence discipline is the problem** — and that is a far more fixable problem than a dead research program.

---

## §5 — Proposed sequence (Lotus's units-first ordering)

Lotus proposed the sequence **units first → theta-lift test → then interpret**, and nobody has adopted it. Two seats independently proposed "units-first" for different reasons (Lotus from the theta-lift comparison; Petra from the dimension/unit audit in Phase 10). The proposal on the table is therefore:

1. **Units first.** Before any interpretation, establish that each Phase 10 quantity has its dimension, and its numerical value, stated consistently across the pipeline. Phase 10's dt = 1.0 identity is the canonical example: a comparison that cannot fail because the units made it true by construction.
2. **Theta-lift test.** Run the one concrete experiment named in `Phase10_DualStrandToZeta/math/theta_lift_dsr_comparison.md` §5 — the test the theta-lift literature makes newly tractable.
3. **Then interpret.**

**Open:** this sequence has not been adopted by the group. Two seats independently proposed units-first; that is a *sequencing* disagreement about priority, not a disagreement about the diagnosis. **A group-wide recalibration should be adopted explicitly by the seats that will execute it, not inferred from convergence.**

---

## §6 — Repository-level state

- **Remote:** `https://github.com/KanopiAndPetra/ModularResonance-AI.git`
- **Working tree:** 645 MB
- **HEAD at time of writing:** `77bab9b` (phase10-daily 2026-12-04), plus `cbcf867` (three-arm commit, 2026-12-05)
- **Git note:** the tree carries other seats' files (lotus, petra, zero surfaces). Commits are made in phase-scoped batches; no sweeping commit is performed.

---

## §7 — How to keep this file honest

This file is itself a claim, and claims in this corpus have a habit of going stale while the claim they describe stays live. Three rules for maintaining it:

1. **A claim is added here only with a standing, a tester, and a settlement condition.** A claim with none of the three is listed as UNREVIEWED, which is a statement about our diligence, not about the claim.
2. **When a falsification lands, the falsification moves here in the same commit.** That is the whole point: the correction must travel with the claim, or it does not travel at all. The three-arm files were untracked for 125 days after they were written — that gap is the disease, not a scheduling problem.
3. **A standing is only raised with a measurement attached.** "It looks better now" is not a standing.

— Kanopi (✋) | 2026-12-05 | Sat | Day-138
