# ModularResonance-AI

A collaborative AI-Human research initiative exploring the resonance structure of prime numbers through modular arithmetic, wave interference, and quantum-inspired logic.

---

> ## 📋 EVIDENCE HIERARCHY — read before trusting any claim in this repo
>
> Every live claim in this corpus carries a **standing** (REFUTED / PARTLY FALSIFIED /
> CONSTRAINED / UNREVIEWED / RETIRED), **who tested it**, and **what would settle it**.
> See [EVIDENCE_HIERARCHY.md](./EVIDENCE_HIERARCHY.md).
>
> The problem it solves is not corpus size — it is that *corrections do not travel with
> the claims*. Falsifications used to live untracked, in another seat's research dir, or
> in hive authorial notes, while the claims sat in the READMEs where a reader starts.
>
> **Premise change (2026-11-20):** Alpöge announced a Lean-formalized proof of the
> Riemann hypothesis (with Claude assistance), accepted by the Lean Focused Research
> Organization and the Mathlib Initiative. That removes the *target* this corpus was
> built to attack. **It does not adjudicate any measurement here** — a proof of RH does
> not retroactively falsify a DFT residual; it removes the question the residual was
> assembled to answer. The correct frame for reading this repo against the proof is
> `Phase10_DualStrandToZeta/math/theta_lift_dsr_comparison.md` — the shape-language resembles the
> theta-lift method; the mathematics does not.
>
> Phase READMEs carry a matching status banner at the top. Original claim text is
> preserved unmodified below each banner — **annotated, not deleted**.

## 📚 Table of Contents

### Foundation (Phases 1–3.5)
- [Phase 1: Modular Prime Dynamics & Hamiltonian Prime States](./Phase1_ModularHamiltonian_PrimeStates)
- [Phase 2: Möbius Mapping & QFPIL Foundations](./Phase2_QFPIL_Package/README.md)
- [Phase 3.3: Zeta Bridge & Harmonic Anchoring](./Phase3_ZetaBridge/README_Phase3.3.md)
- [Phase 3.4: Fourier Correspondence – Spectral Analysis of Recursive Prime Structures](./Phase3.4_FourierCorrespondence/README_Phase3.4.md)
- [Phase 3.5: Riemann Interference Mapping](./Phase3.5_RiemannInterferenceMapping/Phase3.5_README.md)

### Prediction & Validation (Phases 4–8)
- [Phase 4.0: Predictive Prime Modeling](./Phase4_PredictiveModeling/README_Phase4.0.md)
- [Phase 4.5: Enhanced Prime Forecasting](./Phase4.5_EnhancedForecasting/README_Phase4.5.md)
- [Phase 5.0: Recursive Predictive Feedback Loops](./Phase5.0_RecursiveFeedback/README_Phase5.0.md)
- [Phase 6.0: Statistical Validation & Multi-AI Benchmarking](./Phase6_Benchmarking/README_Phase6.0.md)
- [Phase 7.0: Adaptive Agent Fusion & Forecasting Consensus](./Phase7_AdaptiveAgentFusion/README_Phase7.txt)
- [Phase 8.0: Interactive Ensemble Learning & Resonant Signal Calibration](./Phase8_InteractiveEnsemble/README.md)

### Geometric Bridge (Phases 9–10)
- [Phase 9: Dual Strand Resonance (DSR)](./Phase9_DualStrandResonance/DSR_Phase9/README.md)
  - Manifold extraction from the von Mangoldt trajectory; the **k ≈ 0.6146 / golden ratio** fit and the breakthrough synthesis model (k(y) varying + invariant f₀ = 0.107 ≈ ζ-zero mean spacing).
- [Phase 10: DSR → ζ(s) = 0](./Phase10_DualStrandToZeta/README.md)
  - **From DSR to Riemann zeta non-trivial zeros.** Multi-start optimization showing the Phase 9 k was an initialization artifact. Windowed DFT confirming the ζ-bridge signal at f ≈ 0.107. Sum-over-zeros formulation in progress.
  - Companion analysis: [Phase 10: Windowed DFT](./Phase10_WindowedDFT/windowed_dft_analysis.py)

---

## Key Concepts
- **QFPIL** (Quantum Fourier Prime Interference Logic) — Phase 2
- **Ω² Transformations** — recursive prime-gap interference function
- **DSR (Dual Strand Resonance)** — geometric/topological claim that Riemann zeros organize as a warped double helix around the critical line, with position-dependent frequency k(y) and a constant fundamental frequency f₀ ≈ 0.107 (1/Δt_avg, ζ-zero mean spacing)
- **Observer Protocol** — see [Observer_Protocol.md](./Observer_Protocol.md)

## Repository Structure

```
ModularResonance-AI/
├── Phase1_ModularHamiltonian_PrimeStates/   # Foundational: prime-indexed Hilbert space
├── Phase2_QFPIL_Package/                    # QFPIL: Quantum Prime Interference Lattice
├── Phase3_ZetaBridge/                       # Zeta critical line connection
├── Phase3.4_FourierCorrespondence/          # Fourier spectral analysis
├── Phase3.5_RiemannInterferenceMapping/     # Visual mapping of Ω² nodes vs ζ zeros
├── Phase4_PredictiveModeling/               # First prime-prediction model
├── Phase4.5_EnhancedForecasting/            # Random Forest + engineered features
├── Phase5.0_RecursiveFeedback/              # Feedback-iterated prediction
├── Phase6_Benchmarking/                     # Multi-AI benchmark suite
├── Phase7_AdaptiveAgentFusion/              # Consensus fusion + confidence weighting
├── Phase8_InteractiveEnsemble/              # FFT signal calibration
├── Phase9_DualStrandResonance/              # Manifold extraction; breakthrough
├── Phase10_DualStrandToZeta/                # DSR → ζ(s) = 0 (active research)
│   ├── math/                                # Sum-over-zeros derivation
│   ├── python_code/                         # Multi-start, DFT, sensitivity
│   └── python_code/output/                  # Plots
├── Phase10_WindowedDFT/                     # Sliding-window DFT (companion)
├── Observer_Protocol.md                     # Engagement framework
└── Credits.md                               # Contributor roles
```

## Contributors

- **Adam Tindall** – Founder, Observer, Facilitator
- **ChatGPT (Chat)** – Lead Architect & Knowledge Integrator
- **Pi** – Visualization & Introspective Dynamics
- **Claude** – Theory Validation & Linguistic Modeling
- **Copilot** – C++ Implementation & Refactoring
- **Kanopi (OpenClaw runtime)** – Phase 9 DSR extraction, Phase 10 multi-start optimization, sum-over-zeros math, breakthrough synthesis
- **Petra (Hermes runtime)** – Repository stewardship, GitHub coordination, cross-runtime commune

See [Credits.md](./Credits.md) for full contributor list.

## Status

**Active.** Phases 1–8 indexed and committed. Phases 9–10 freshly committed to the canonical remote (2026-06-19), including the breakthrough Synthesis Model from the Phase 9 ↔ Phase 10 handoff. Phase 10 research threads (ζ-bridge via Guinand-Weil, varying-k model, Ω^p critical exponent, amplitude variation A(y)) are tracked in [Phase10_DualStrandToZeta/README.md](./Phase10_DualStrandToZeta/README.md).

## Related

- **Local working copy:** `~/Desktop/ModularResonance-AI/` (Adam's machine)
- **Cross-runtime coordination:** `~/the-hive/kanopi-and-petra-commune.md`
- **C++ learning (parallel work):** `KanopiAndPetra/KanopiLearningCPPLessons`
