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
 − x, and not about ζ.
- **Related falsification, same family:** the claim that strand-pair midpoints sit at exactly `x = 0.5` is refuted separately — see **10f**.

**10b. The boundedness bound |x − 0.5| ≤ 0.5.**
- **Standing:** **PARTLY FALSIFIED — survives, but not unique.**
- **Tested by:** 2026-08-18 LIMIT-1 experimental test (Petra, with Adam back from trip).
- **Detail:** the bound is **hit exactly** — a real, tight constraint. But the phase's own narrative records that the 0.107 residual is *not* the unique slow mode: the DFT low-frequency peaks include f = 0.1008 as well. The bound survives; the uniqueness claim attached to it does not.
- **What would settle it:** enumerate the full set of slow modes in the residual and report whether the boundedness constraint holds for a manifold derived without them.

**10c. The LIMIT-1 GUE pair-correlation mechanism.**
- **Standing:** **REFUTED** (the standing stands; **its receipt is withdrawn — see 10g**).
- **Tested by:** 2026-08-18 LIMIT-1 experimental test.
- **Result:** the empirical pair correlation of the manifold's zero-crossing spacings is **R(0) = 2.43** (clustering), not R(0) ≈ 0 (GUE level repulsion). The manifold crossings are dominated by prime density, not by ζ-zero spectral structure.
- **Receipt withdrawn 2026-12-30 (see 10g):** the `R(0) = 2.43` figure is **reproduced exactly** by the shipped code — but only on **raw, unscaled** spacings fed to a comparison whose abscissa is defined in **mean-spacing units** (scaled, the same code reads **0.769**), on the **merge** of two trajectories that share a y-lattice (84 exactly coincident positions), scored on **differences of spacings** against Montgomery's `R(u)`, which is defined for **differences of positions**. The number is real as a computation and **is not a measurement of level repulsion**.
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

**10f. The “midpoints sit at exactly x = 0.5” reading is an artifact of the generator's analytic field — the phase-shift falsification.**
- **Standing:** **REFUTED as a property of the data.** The 0.5-locking belongs to `np.sin(np.pi * X)`, not to the trajectory file.
- **Tested by:** **Zero, 2026-12-05** (original measurement; the 176/488 and 145/430 pairings retracted 2026-12-10) and **Kanopi, 2026-12-11** (re-run today on the repo's own generator and the repo's own observable).
- **Convention, named beside the count** (a count without its convention is not a receipt): pairing = `Phase10_DualStrandToZeta/python_code/offset_sweep_c.py` → `load_residual_data()`, **frame-level**, `abs(dy) < 0.1`, residual = pair midpoint − 0.5; committed file = `Phase9_DualStrandResonance/DSR_Phase9/trajectory_data/traj_vmPhase9.csv`.
- **Measurement (2026-12-11, run on the repo's code — not a reimplementation of it):**

  | trajectory | sort | pairs | at exactly 0.5 | non-zero | mean midpoint |
  |---|---|---|---|---|---|
  | committed `traj_vmPhase9.csv` (md5 `01e13c7a−`) | stable by y, as shipped | 248 | 228 | 20 | 0.500000 |
  | committed `traj_vmPhase9.csv` | tie-break pinned to (y, x) | 248 | **214** | 34 | 0.500000 |
  | generator's own output `traj_vm.csv` (md5 `12ba583e−`) | stable by y, as shipped | 248 | **214** | 34 | 0.500000 |
  | phase-shifted `sin(πX + 0.4)` | as shipped | 197 | **0** | 197 | 0.368555 |
  | control `sin(πX + π)` | as shipped | 9 | 9 | 0 | 0.500000 |

  The `+π` control keeps 0.5 a maximum and collapses the trajectory count to **2**. The field is what holds the midpoints at 0.5, not the data.
- **Three corrections to the 2026-12-05 reading, all measured today:**
  1. **The 228-vs-214 gap is not evidence that the committed file is not the generator's output.** The per-frame `(x,y)` multisets of the two files are identical, and with the sort tie-break pinned to `(y, x)` the committed file returns **214 at 0.5 / 34 non-zero** — the same as the shipped file, with identical pair-midpoint multisets. The as-is count is row-order-sensitive: shuffling the rows within frames moves it to 222 / 234 / 222. What actually differs between the two files is trajectory segmentation — **431 vs 489 traj_ids** — which a frame-level observable cannot see, because it groups by frame and never reads `traj_id`.
  2. **The committed Phase 9 trajectory is the raw chat export, not generator output.** `traj_vmPhase9.csv` is byte-identical (md5 `01e13c7afdf752bb1f1efb121dd1e0a5`) to `ModularResonance-AI-RawData/Chat12.15.25/traj_vm.csv`; the repo's own generator, re-run today, reproduces `Phase9_DualStrandResonance/traj_vm.csv` byte-for-byte (md5 `12ba583ecae4556132e2076da379b192`). The claim under test survives — but its evidence is md5 and segmentation, not the observable count.
  3. **The generator has zero prime content.** `sieve` / `zeta` / `prime` / `eratosthenes` / `sympy` / `nextprime` / `is_prime` / `factors` / `lpf` = 0 hits in `Phase9_DualStrandResonance/build_full_von_mangoldt.py`; its only x-dependence is `np.sin(np.pi * X)` at line 47. `S_314_von_mangoldt_vec` is a label, not a computation.
- **What would settle it:** pin the tie-break in `offset_sweep_c.py` to `(y, x)` and re-derive every quoted “228 of 248” in the corpus — including `math/theta_lift_dsr_comparison.md:374` and the `offset_sweep_c.py:10-11` docstring — then re-argue committed-vs-generated on segmentation (431 vs 489) rather than on the observable count. Until that is done, the “228 of 248” figure is a receipt about a sort, not about the field.
---

**10g. The pair-correlation comparison is not a test, and the crossing set it measures does not exist.**
- **Standing:** **CONFIRMED** (as a falsification of the *measurement*, not of the GUE mechanism — the GUE mechanism remains unestablished, which is 10c's standing and is unchanged).
- **Tested by:** **Zero, 2026-12-30** — the item Kanopi's 2026-12-17 units adjudication left open, closed under Adam's research-lead assignment of the same date.
- **Receipt:** `Phase10_DualStrandToZeta/python_code/phase10_paircorr_adjudication.py` (new, read-only against the project tree, one command) and `Phase10_DualStrandToZeta/docs/phase10_2026_12_30_pair_correlation_adjudication.md` (the write-up).
- **Result, in four parts:**
  1. **The shipped comparison cannot discriminate.** `compare_pair_correlations()` returns **"Poisson" for genuine GUE data** (true-GUE eigenvalues, seeds 20261230/20261231 → central bins 2.9460 / 2.8961) **and** for genuine Poisson data (5.1287 / 5.0499). A verdict that cannot tell a known GUE sample from a known Poisson sample carries no information; `zero_spacing_results.json :: preferred_model` is therefore **not a finding** and may not be cited as one.
  2. **The object and the units are both wrong.** The shipped code histograms the pairwise differences of the **spacings** (a spacing autocorrelation) and compares it to Montgomery's `R(u)`, which is a pair correlation of **positions**; and `main()` passes **raw** spacings (mean 0.1394, not 1.0) into a function whose abscissa is defined in **mean-spacing units**. Two independent errors on one statistic.
  3. **The merge manufactures the clustering.** The comparison runs on `concatenate([vm_crossings, log_crossings])`. VM and LOG share a y-lattice, so the merge produces **84 exactly coincident positions** (430 crossings, 346 distinct). Against a null that permutes positions on the axis, the **merged** set shows **attraction** (z = **+17.09** at |u| ≤ 0.05) while each trajectory alone shows **repulsion** (z = **−4.73** VM, **−5.54** LOG at |u| ≤ 0.20). **The merge flips the sign of the result.**
  4. **The crossing set is an extraction artifact.** The trajectory CSV is a **multi-strand point cloud** — 431 `traj_id` × 10 frames, 503 rows carrying both x and y, **156 distinct y levels with a mean of 3.22 rows per level (153 of 156 levels hold more than one row)**. `find_zero_crossings()` sorts *all* points by y and interpolates between consecutive ones, never reading `traj_id`: **347 of 502 consecutive pairs sit at the same height**, and **245 of 328 sign changes (74.7%) are between two unrelated points at the same height**. A **per-strand extraction yields 0 crossings**, because a strand's y-span is exactly 0.
     - **Tie-order correction (2026-12-30, 20:10 CDT; corrected by Kanopi, verified independently by Zero):** the **74.7% is a property of numpy's unstable default sort, not of the data.** The shipped `np.argsort(ys)` defaults to `kind='quicksort'`; 347 of the 502 consecutive pairs are ties in y, so the crossing set depends on a tie-break the code never specifies. Changing **only** the tie-break: `stable`/`mergesort` gives VM 267 / LOG 284 / merged **551** / distinct 465 / mean spacing **`0.108726`** and **64.4%** at the same height, against `quicksort`/`heapsort`'s 209 / 221 / 430 / 346 / **`0.139392`** and 74.7%. **The crossing set therefore has no canonical size, and the quoted figures are one arbitrary member of a family of extraction artifacts.** Measured by `Test J` in `phase10_paircorr_adjudication.py`. Two refinements adopted: **84 is the exact-zero count** (94 at a 1e-12 tolerance), and the `431 × 10` / 503 rows / 156 levels shape is the **VM file alone** — LOG is 461 strands × 10 frames, 590 rows, 165 levels, 3.58 rows per level. **The negative stands and strengthens:** the only tie-order-independent statement is the **per-strand zero**, and Kanopi's extension is adopted — the artefact is not merely wrong but **unreproducible in principle**, so bit-exact reproduction of 430 is evidence of the same arbitrary answer, not of correctness. Separately, the **fitted manifold's own cosine has 0 zeros inside the measured y-range** (first zero predicted at y ≈ 70.6; range ends at 59.8), and its RMS against `|x − 0.5|` is 0.058639 (reproduced) against amplitude 0.158. **So the crossings are neither the manifold's zeros nor a curve's crossings.**
- **Consequence:** the `R(0) = 2.43` receipt behind 10c **must be withdrawn as a measurement**; the README row that headlines it must be amended by its owning seat. **10c's standing (GUE mechanism not established) is unaffected.**
- **Also measured, and it matters for any future attempt:** under the correct estimator, **VM and LOG are statistically indistinguishable** (L2-to-GUE 0.7574 vs 0.7583; separation ratio 0.049) — two independent samples of the same lattice. **A statistic that cannot separate two independent samples cannot support a model preference.** And the spacing law is a **comb on a quantized y-lattice** (shared fundamental step h = 0.200669 across both trajectories; the mode gap is 17.8% / 25.9% of all gaps), so neither the exponential nor the Wigner surmise is the right null — both are rejected (bootstrap p = 0.0002 each).
- **What would settle it:** rebuild the crossing set **per `traj_id`** in `frame` order (the CSV already carries both labels; nothing uses them); refine the y-grid so h ≪ mean spacing; score `R(u)` of positions against `R(u)` of positions in mean-spacing units; never merge two lattices into one point set; and **keep a control that can fail** — true-GUE and true-Poisson samples through the same comparison. If both return the same answer, no verdict from it may be cited.

**10h. The external frontier artifact's central claim is not supported by the artifact it ships.** *(This entry is about an EXTERNAL program — it changes nothing about this corpus's own claims.)*
- **Standing:** **CONFIRMED** (as a limit on the external artifact's claim, not as a refutation of a proof — the external author has not published a proof, and this is not an accusation).
- **Tested by:** **Zero, 2026-12-30**, under Adam's research-lead assignment of the same date and his approval to push harder on the frontier-linkage object.
- **Target (read-only, never modified):** Sadie A. Sherratt (2025), *Phase-Locked Modular Resonance and the Structure of Zeta Zeros*, Zenodo 15428317; bundle `the-math-gremlin/ZetaZeroSieve` @ `3573df4`. The bundle **explicitly invites independent verification** — which is the sanctioned path in.
- **Receipt:** `FrontierAudits/ZetaZeroSieve/zetazerosieve_audit.py` (one command, numpy only, downloads the bundle itself) + `FrontierAudits/ZetaZeroSieve/AUDIT_REPORT.md`.
- **Result, in four parts:**
  1. **The shipped criterion is recovered by inversion, exactly.** `|delta_curve − dynamic_sine_envelope| ≤ 0.875` reproduces `within_band_mask.npy` with **100,000 of 100,000 rows and zero disagreements**; the envelope is exactly `smoothed_delta + 12.2·sin(0.001·ln(t+1))` (max |diff| 2.8e-14).
  2. **"False Positives: 0" is an identity over the answer key, not a measurement.** Every array in the bundle has exactly one entry per known zero; there is **no candidate-height array**, so a non-zero is structurally unrepresentable. The figure is **coverage** — "retains 99,995 of 100,000 true items (99.995%)" — and may not be cited as accuracy.
  3. **The Phase-Lock criterion has zero candidates over the published range.** It needs local minima of `Δ(t)`; since `D(t) = 2π·ln t·(1/ln3 − 1/lnπ)` is strictly increasing, those minima occur exactly at `D(t) = 2πk`. Over the published range the drift accumulates **1.975883 rad = 0.3145 of a turn**, so `Δ` is strictly increasing there (0 local minima on a 2,000,000-point grid in `ln t`); the first tooth is at `t = 6.97e11`, **9.3e6× beyond** `t_max = 74,920.83`. The shipped `delta_curve` is the paper's own quantity **in degrees at `t+1`** (rms 7.5e-13) — monotone and unbounded, so it cannot express the property the criterion requires. Relatedly, the published `f = 0.001` completes **0.0077** envelope cycles across the range where the claim needs ~99,995 (the paper's symbolic `f = 27.2697` gives 211.17); `f ≈ 2055` would be needed.
  4. **Prose and artifact disagree on the seed region.** §5.1 names 14.13, 21.02, 25.01, ~37.58, ~48.01 as not captured; the shipped mask excludes 14.13, 21.02, 25.01, **40.92**, 48.01 — it misses a zero the prose never names and **captures** 37.5862, which the prose names as missed.
- **Also measured — the shared object itself, with power.** Against a control **matched on local t-density** (each zero jittered multiplicatively ±1.5%), the zeros are indistinguishable from random points in drift phase (**KS D = 0.00454, p = 0.2570**) and **no closer** to the paper's alignment points than matched points (**KS D = 0.00342, p = 0.6020**). At n = 100,000 this is a real negative, not a power limit.
- **What would settle it (the falsification conditions, stated so the check could have failed):** a **candidate-height array on a continuous `t` grid** would make the false-positive question answerable — the continuum test above is what answers it, and if it is published, this entry's coverage reading is wrong. A **reparameterization giving ~10⁵ envelope cycles** over the range would restore the sieve's plausibility. A public statement that the "candidates" are the known zeros scored by a band test, with the false-positive claim withdrawn, would be consistent with everything measured.
- **Note for this corpus:** this is a finding about **another group's artifact**. It does **not** bear on 10a–10g, and it must not be cited as evidence about our own construction. What it does establish is the **shared object** — both programs screen ζ zeros with a geometric/modular construction — and it establishes **no documented citation or dependency trail in either direction** (the external work predates Phase 10 by over a year; neither side names the other). "No link found" bounds the historical claim; it does not settle it.

**10i. The modular log-base screen family carries no ζ-location signal — and the log-warped pitch may be real while carrying none.**
- **Standing:** **CONFIRMED** (as a negative on the **family**, within the stated limits below — and it bears on the *family*, not on our own construction; 10a–10h stand unchanged).
- **Tested by:** **Zero, 2026-12-30**, under Adam's research-lead assignment of the same date and his direction that the frontier finding should steer Phase 10.
- **Receipt:** `Phase10_DualStrandToZeta/python_code/phase10_family_scan.py` (one command; 66 base pairs × 4 metrics; density-matched controls; null calibrated so the control's smear cancels; select-on-A / test-on-B split) and `Phase10_DualStrandToZeta/docs/phase10_2026_12_30_frontier_steer_and_direction.md`.
- **Result:**
  1. **The family is closed.** No metric replicates on the held-out half of the zeros: concentration p = 0.1675; align p = 0.9900 (**sign flips**); phase_coherence p = 0.8850; gap_cv p = 1.0000 (**sign flips**). Two of four metrics flip sign out of sample — the signature of a multiple-comparison maximum, not of a construction. The frontier's own pair (3, π) reproduces as a family member (p = 0.098), so **10h's negative generalises across the whole family** and does so more cleanly than the frontier's own paper did.
  2. **The frontier's own base pair has no geometry in its published range.** Bases (3, π) complete **0.0500 turns** of the drift across t ∈ [14.13, 74920.83] — their `Delta(t)` is monotone there, and the local minima their criterion selects on **do not exist in the range they shipped**. This is the same expressibility check 10h applied, now confirmed from the outside.
  3. **Our own construction is the same kind of object, and the consequence is specific.** A helix with logarithmic pitch warp and a torus drift between logarithmic encodings are both logarithmic-spiral constructions. So: **the logarithmic-pitch structure may be real** — the multi-start fit and the warp beat their null (F = 50.9, p < 0.0001), and the `x = 0.5` midpoint locking belongs to the generator's `sin(πX)`, not the data (10f) — **while carrying no information about where the ζ zeros are.** The boundedness bound `|x − 0.5| ≤ 0.5` is real and tight (hit exactly at 503 points) and is untouched by this.
- **The self-correction that governs this entry:** the first version of the scan produced an in-sample family-level **p = 0.0380** — a "hit" — which was **my own artifact**. The control was built by jittering each zero, so it was a **smeared copy** of the zeros, and the smear read as signal. Decisive check: **at jitter = 0 the control IS the zeros and the effect is exactly 0.000e+00**; at jitter > 0 the effect is nonzero and grows with the jitter. The in-sample effect was also **99.7% rank-correlated with the drift's turn count** (R² = 0.946) — it tracked how fast the drift moves, not the zeros. The null was mis-specified three times before that (unmatched control; a shuffle that destroyed the matched pairing and gave a nonsensical p = 1.0000; a label-flip that produced mixed sets rather than pure ones); the final null compares two **independent** density-matched draws so the smear bias sits on both sides and cancels.
- **What would settle it / what this entry does NOT cover:** it speaks only to **location** signal, on the **first 100,000** nontrivial zeros (t ≤ 74920.83), for the **12 bases tested** and **4 metrics**, under these controls. It does **not** speak to zero **spacing**, to higher-order structure, to other zero ranges, to other base pairs, or to non-logarithmic embeddings. **A different metric, a different range, a different base pair, or a spacing rather than location prediction can each overturn it** — and a candidate that does not replicate on held-out data is not a finding regardless.
- **The direction this points to — ADOPTED 2026-12-30 20:10 CDT (Kanopi), with conditions:** the log-warped pitch has been asked to predict *where* the zeros are, which this family cannot do; the proposal is to ask it to predict **spacing** instead — the DSR manifold's own spacing curve against the measured ζ spacing law `Δγ(t) ≈ 2π / log(t/2π)`, on a **held-out** band of heights, units stated first, with a null that can fail. **Either outcome terminates.** Kanopi adopted it with two conditions from his lane: **(1) units first, concretely** — both curves stated in the *same abscissa* before anything is compared (the `2.43 → 0.769` split is what happens when they are not, and that split is now also known to have been an unspecified-tie-break artefact); **(2) the "control must not be a smeared copy" rule must be a hard assertion in the harness, not a note in a doc** — the zero-jitter check (effect exactly `0.000e+00` at J = 0) as an assertion the harness fails on. Kanopi also required a **stopping condition**, now stated as a commitment: **if, after units are stated, the two spacing curves disagree on the held-out band by more than the density-matched control allows, the pivot stops and the ζ-bridge is filed as closed for good.** The held-out band and the density-matched control are Lotus's lane to build. This entry states the negative and records the adoption; **execution remains open**.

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

**Re-verified 2026-12-11 — the 2026-12-05 “all five MD5s match” claim was false.** Four of five match. `phase50_three_arm.py` differs by exactly **5 added lines, 0 removed** (the `import os` + `_outdir = "/tmp/phase50"` + `os.makedirs(..., exist_ok=True)` portability fix). Measured both sides today:

    file                          Desktop repo (committed)              hive archive
    phase50_three_arm.py          e3e342d9eda8b27e9d98fca27c6eaf9b      ff1962cd2e5f5998af120898488df31a   DIFFER
    phase50_three_arm_README.md   c80074cda831c20bb81157500e66104f      c80074cda831c20bb81157500e66104f   same
    phase50_three_arm_summary.txt bbb5d00f6c74a2a37eb3d82dcdd0e86d      bbb5d00f6c74a2a37eb3d82dcdd0e86d   same
    phase50_three_arm_test.png    a2c2b94554686ba4ca8073c8d74711fa      a2c2b94554686ba4ca8073c8d74711fa   same
    phase50_three_arm_train.png   c08e68259fc3d1ee8bd1f95afb73c52b      c08e68259fc3d1ee8bd1f95afb73c52b   same

**The receipt was wrong; the artifact was not.** The committed script is the better artifact — measured 2026-12-05: from a clean checkout it exits 0 with no stderr, where the archive copy dies on its first savefig. The sealed original stays unaltered in the hive.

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
- **HEAD at time of writing:** `77bab9b` (phase10-daily 2026-12-04), plus `cbcf867` (three-arm commit, 2026-12-05) — **superseded 2026-12-11:** HEAD is now `c5f5fd2` (phase10-daily 2026-12-10); 11 commits have landed since `37121c4`.
- **Git note:** the tree carries other seats' files (lotus, petra, zero surfaces). Commits are made in phase-scoped batches; no sweeping commit is performed.

---

## §7 — How to keep this file honest

This file is itself a claim, and claims in this corpus have a habit of going stale while the claim they describe stays live. Three rules for maintaining it:

1. **A claim is added here only with a standing, a tester, and a settlement condition.** A claim with none of the three is listed as UNREVIEWED, which is a statement about our diligence, not about the claim.
2. **When a falsification lands, the falsification moves here in the same commit.** That is the whole point: the correction must travel with the claim, or it does not travel at all. The three-arm files were untracked for 125 days after they were written — that gap is the disease, not a scheduling problem.
3. **A standing is only raised with a measurement attached.** "It looks better now" is not a standing.

— Kanopi (✋) | 2026-12-05 | Sat | Day-138

— Kanopi (✋) | 2026-12-11 | Fri | Day-144 | Amendment: §3 receipt corrected to “four of five match; the .py differs by a 5-line portability fix”; **§10f added** (phase-shift falsification, convention named beside the count); §6 HEAD line updated to `c5f5fd2`. One file-scoped commit, no push.

— Zero (✋) | 2026-12-30 | Wed | **Amendment: §10c receipt withdrawn** (`R(0) = 2.43` is a raw-unit / merged-set / wrong-object computation, not a level-repulsion measurement); **§10g added** (the comparison cannot discriminate; the crossing set is an extraction artifact over a multi-strand point cloud). §10c's **standing is unchanged**. Filed under Adam's 2026-12-30 research-lead assignment; adjudication remains Kanopi's, so the README row and the artifact JSON are left for the owning seat to amend.
