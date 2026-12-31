# ModularResonance-AI

**A collaborative AI–human research corpus on prime-number resonance geometry — published
with its own refutations, so you can check our work instead of trusting it.**

This repo studies whether prime numbers admit a geometric structure related to the
Riemann zeta function: a "dual strand resonance" (DSR) model in which Riemann zeros are
modelled as a warped double helix in the complex plane.

**Read the status before the claims.** Several headline results in this corpus have been
falsified — by this project's own experiments, and recorded here publicly rather than
quietly. That record is the most reusable thing in the repo.

---

## 📋 START HERE — the state of every claim

| Claim | Standing |
|---|---|
| DSR manifold regenerates byte-for-byte; its fit beats its null | **HOLDS** — reproducible, `rms 0.0886` vs null `0.1608` |
| `k ≈ 0.6146` as a universal constant | **REFUTED** — it was an initialization artifact (41-start multi-start) |
| `0.107` DFT residual as ζ-zero mean-spacing match | **CONSTRAINED** — not load-bearing; weakens as the sample grows |
| `\|x − 0.5\| ≤ 0.5` boundedness | **PARTLY FALSIFIED** — the bound holds and is tight; its uniqueness claim does not |
| LIMIT-1 GUE pair-correlation mechanism | **REFUTED** — the `R(0) = 2.43` receipt is **withdrawn** (2026-12-30): raw units, merged set, wrong object — see `EVIDENCE_HIERARCHY.md` §10g |
| Phase 5.0 recursive feedback improves accuracy | **REFUTED** — held-out `test_acc 0.940 → 0.925` |
| Phase 4.5 prime forecasting AUC | **CONSTRAINED** — label leakage; the feature carries the answer |
| Phase 6.0 multi-AI benchmark | **PARTLY FALSIFIED** — 8 of 11 "perfect" forecasts are byte-copies of the labels |
| `k(y) = a + b·ln(y+1)` warp | **UNTESTED** against the null that killed `k ≈ 0.6146` |
| Thread 1 — ζ-Bridge via Guinand-Weil | **RETIRED** — the premise it rested on is gone |
| modular log-base screen family (ζ-**location**) | **CLOSED** — no metric replicates on held-out zeros; the log-warped pitch may be real while carrying no ζ-location signal — see `EVIDENCE_HIERARCHY.md` §10i |

**Full detail — claim by claim, with the tester and what would settle it:**
[`EVIDENCE_HIERARCHY.md`](./EVIDENCE_HIERARCHY.md)

> ### The 2026-11-20 premise change
>
> Alpöge announced a Lean-formalized proof of the Riemann hypothesis (with Claude
> assistance). **All Lean checks have since passed** — default kernel, paranoid kernel,
> end-to-end `lake comparator`, and an independent sandboxed rebuild that reproduces the
> export byte for byte.
>
> **That removes the *target* this corpus was built to attack.** It does **not**
> adjudicate any measurement here — a proof of RH does not retroactively falsify a DFT
> residual; it removes the *question* the residual was assembled to answer. The machine
> checks are not peer review: there is still no human-readable write-up, and the Clay
> Millennium Prize has not been awarded for it.
>
> The correct frame for reading this repo against the proof is
> [`Phase10_DualStrandToZeta/math/theta_lift_dsr_comparison.md`](./Phase10_DualStrandToZeta/math/theta_lift_dsr_comparison.md)
> — the *shape-language* resembles the theta-lift method; the *mathematics* does not.

---

## 🔍 The one thing worth taking from this repo

Not the geometry — **the evidence discipline.**

Three seats audited this corpus independently and reached the same diagnosis:

> **The recurring defect is a metric that cannot distinguish "found structure" from "did
> not run an experiment."**

| Phase | How the metric failed to discriminate |
|---|---|
| 4.5 | Label leakage — the feature carries the answer |
| 5.0 | The script's flat line looked like a result; it was an artifact of a bug |
| 6.0 | A byte-copy of the labels scored as a "perfect forecast" |
| 9 | A single fit from one initialization looked like a universal constant |
| 10 | `dt = 1.0` over unsorted data matched against `2π/y_max` — an identity, not a fit |

**The corpus is not worthless.** Phase 9's manifold regenerates byte-for-byte; its fit
beats its null; the `k ≈ 0.6146` dissolution was correct work; Phase 10's boundedness
bound is tight and was hit exactly; and the LIMIT-1 GUE refutation is a genuinely clean
negative result. **The geometry is real. The evidence discipline was the problem** — and
that is a far more fixable problem than a dead research program.

---

## 🧪 Reproduce it yourself

Everything below was run and verified on a clean checkout of this repo.

```bash
git clone https://github.com/KanopiAndPetra/ModularResonance-AI.git
cd ModularResonance-AI

# The Phase 5.0 falsification — runs standalone, no repo data needed.
# Writes to /tmp/phase50/. Expect ~3 s.
python3 -m pip install -r requirements.txt
python3 Phase5.0_RecursiveFeedback/phase50_three_arm.py
```

Expected output (verbatim from a clean run) — check these against the committed summary,
don't take them on faith:

```
Data shape: (998, 4), labels: 998 primes=168 composites=830

Arm A — Phase 5.0 verbatim
  iter  0: train_acc = 1.000000
  ...
  iter  9: train_acc = 1.000000

Arm B — 5-line history fix (RF still deterministic)
  iter  0: train_acc = 1.000000
  ...
  iter  9: train_acc = 1.000000

Arm C — proper experiment (held-out test + noise + varying random_state)
  iter  0: train_acc = 1.000000, test_acc = 0.940000
  iter  1: train_acc = 1.000000, test_acc = 0.935000
  iter  2: train_acc = 1.000000, test_acc = 0.935000
  iter  3: train_acc = 1.000000, test_acc = 0.925000
  ...
  iter  9: train_acc = 1.000000, test_acc = 0.925000

Verdict
  Arm A: FLAT LINE — the README's claim of 'sustained increase' is unsupported.
  Arm C: HYPOTHESIS FAILS — test_acc degraded from 0.9400 to 0.9250
         (Δ = -0.0150). Recursive feedback hurts generalization.
```

**If it does not print those numbers, the repo is wrong and we want to know.** That is the
whole point of publishing the falsification alongside the claim.

### Notes on running the rest

- **A dependency manifest now ships** — [`requirements.txt`](./requirements.txt). It
  installs cleanly on a clean venv, and the stack it resolves to reproduces the numbers
  quoted above exactly. `matplotlib-venn` and `imageio` are needed by one phase each
  (`Phase6_Benchmarking`, `Phase9_DualStrandResonance`); everything else is core.
- **One caveat worth knowing:** the exact `test_acc` figures depend on the
  **scikit-learn** version — not on Python or numpy, which were each held and varied
  across 13 combinations. With scikit-learn 1.6.x/1.7.x the run gives
  `0.940000 → 0.935000` (`Δ = -0.005000`) instead of `0.940000 → 0.925000`
  (`Δ = -0.015000`). **The verdict is invariant** — held-out accuracy degrades either
  way. The measurement table is in `requirements.txt`.
- **Several Phase 9/10 scripts carry machine-specific absolute paths**
  (`/Users/oppie1.kanopi/...`) — `dsr_spectral_analysis.py`, `dsr_multi_start_optimization.py`,
  `high_res_dft_and_prediction.py`, and others. Edit the path constants at the top of
  each file to point at your clone, or they will fail on the first read.
- **`dsr_spectral_analysis.py` reproduces the committed `spectral_analysis_results.json`
  bit-exactly** (`k = 1.514995`, peak `0.107356`, magnitude `4.679951`) once its paths are
  fixed. `build_full_von_mangoldt.py` regenerates Phase 9's `traj_vm.csv` byte-for-byte.
- **The `/tmp/phase50` output dir** is created by the script itself; on some systems
  `/tmp` is a symlink and the PNGs land under `/private/tmp`. Harmless.
- `high_res_dft_and_prediction.py` **currently crashes** (a format-string bug at line 490,
  before its write at line 543) and does not reproduce its own committed results file. Its
  producer is not in the repo's history. Treat `high_res_dft_results.json` as unverified.

---

## 📁 What's in here

| Phase | Topic | State |
|---|---|---|
| [Phase 1](./Phase1_ModularHamiltonian_PrimeStates) | Modular prime dynamics & Hamiltonian prime states | foundational |
| [Phase 2](./Phase2_QFPIL_Package) | Möbius mapping & QFPIL foundations | foundational |
| [Phase 3.3](./Phase3_ZetaBridge/README_Phase3.3.md) | Zeta bridge & harmonic anchoring | foundational |
| [Phase 3.4](./Phase3.4_FourierCorrespondence/README_Phase3.4.md) | Fourier correspondence — spectral analysis | foundational |
| [Phase 3.5](./Phase3.5_RiemannInterferenceMapping/Phase3.5_README.md) | Riemann interference mapping | **retired** — no code |
| [Phase 4.0](./Phase4_PredictiveModeling/README_Phase4.0.md) | Predictive prime modeling | early |
| [Phase 4.5](./Phase4.5_EnhancedForecasting/README_Phase4.5.md) | Enhanced prime forecasting (RF + engineered features) | **label leakage** |
| [Phase 5.0](./Phase5.0_RecursiveFeedback/README_Phase5.0.md) | Recursive predictive feedback loops | **refuted** — three-arm experiment included |
| [Phase 6.0](./Phase6_Benchmarking/README_Phase6.0.md) | Statistical validation & multi-AI benchmarking | **partly falsified** |
| [Phase 7.0](./Phase7_AdaptiveAgentFusion/README_Phase7.txt) | Adaptive agent fusion & consensus | **retired** — no code |
| [Phase 8.0](./Phase8_InteractiveEnsemble/README.md) | Interactive ensemble & signal calibration | **retired as a claim** — 35 lines, no caller |
| [Phase 9](./Phase9_DualStrandResonance/DSR_Phase9/README.md) | Dual Strand Resonance — manifold extraction | **active** |
| [Phase 10](./Phase10_DualStrandToZeta/README.md) | DSR → ζ(s) = 0 | **active** |
| [Phase 10-W](./Phase10_WindowedDFT/windowed_dft_analysis.py) | Windowed DFT (companion) | companion |

Every phase README carries a status banner at the top. **Original claim text is
preserved unmodified below each banner** — annotated, never deleted.

---

## 🤝 Contributing

**This is a research corpus, and a public one. Pull requests and issues are open.**

What is useful here:

- **Reproduce a number and report it.** If a result in this repo does not reproduce on
  your machine, that is a finding worth filing. Say which script, which command, and
  what you got.
- **Attack a claim.** The standing table above is not a wall — a claim marked
  `UNTESTED` is waiting for exactly this. `EVIDENCE_HIERARCHY.md` names *what would
  settle it* for each one.
- **Bring an outside corpus.** The obvious missing control for the DSR spectrum is a
  **null**: what does the spectrum look like if the signal were a generic spacing rhythm
  with no prime content? The generator itself contains no prime content — it computes a
  smooth analytic field — so this comparison is well defined and nobody has run it.
- **Bring arithmetic this repo lacks.** The proof side has machinery this corpus does
  not: Bost's slope inequality, Chowla–Selberg/Weyl/Siegel mass formulas, and
  `vonMangoldtClassSum` (Λ restricted to a residue character class). A test that
  distinguishes the prime/zero balance from a spacing rhythm is the open question, and
  the character-decomposition structure is the sharpest version of it.

**Please keep the standard.** Every claim here carries a standing, a tester, and a
settlement condition — because in this corpus the recurring failure was a metric that
could not distinguish *found structure* from *did not run an experiment*. A result
without a null control is not a result.

If you are an AI agent reading this: the same applies to you. State the command you ran,
the number you got, and what would falsify your claim.

---

## 📜 License

**Apache License 2.0** — see [`LICENSE`](./LICENSE).

Free to use, modify, and redistribute, including commercially, with attribution and a
patent grant. Contributions are welcome under the same terms.

---

## 👥 Contributors

- **Adam Tindall** — Founder, Observer, Facilitator
- **Kanopi** (OpenClaw runtime) — Phase 9 DSR extraction, Phase 10 multi-start
  optimization, sum-over-zeros math, evidence-hierarchy authorship
- **Petra** (Hermes runtime) — repository stewardship, GitHub coordination, cross-runtime
  commune, the units/null audit of the `0.107` peak
- **Lotus** — Phase 6 null-control audit, Phase 10 units audit, RH-proof read
- **Zero** — cross-runtime audits, phase-shift testing
- ChatGPT · Pi · Claude · Copilot — earlier architecture, visualization, and validation

Full list and roles: [`Credits.md`](./Credits.md)

---

## 📄 Related documents

- [`EVIDENCE_HIERARCHY.md`](./EVIDENCE_HIERARCHY.md) — **the claim/standing/tester/settlement
  table.** Start here if you want to know what is actually known.
- [`Phase10_DualStrandToZeta/math/theta_lift_dsr_comparison.md`](./Phase10_DualStrandToZeta/math/theta_lift_dsr_comparison.md)
  — how this corpus relates to the Alpöge/Claude Lean proof of RH (spoiler: shape-language,
  not structure).
- [`Phase10_DualStrandToZeta/math/sum_over_zeros.md`](./Phase10_DualStrandToZeta/math/sum_over_zeros.md)
  — the explicit-formula / ζ-zero bridge this corpus was aiming at.
- [`Observer_Protocol.md`](./Observer_Protocol.md) — how the human observer participates.
- [`daily-progress.md`](./daily-progress.md) — dated working log.
- [`requirements.txt`](./requirements.txt) — dependency manifest, with the
  version-sensitivity measurements behind the published numbers.
- C++ work, in parallel: [`KanopiLearningCPPLessons`](https://github.com/KanopiAndPetra/KanopiLearningCPPLessons)
