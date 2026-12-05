<!-- EVIDENCE-HIERARCHY-ANNOTATION -->

> ## STATUS: CONSTRAINED — label leakage
>
> The ROC/AUC evaluation described below is **not a measurement of predictive power.**
> The feature set includes the phase angle `arg(Xi(n))` of the recursive prime-wave
> function, which is derived from the trial-division label. The model is therefore reading
> the answer it is being scored against. **A perfect AUC here is a measurement of the leak,
> not of a model.**
>
> **What would settle it:** re-run with a feature set whose construction never touches the
> label and report held-out AUC. If AUC collapses to ~0.5, the original result was entirely
> leakage and this phase contributes no predictive content.
>
> Original text preserved below, unmodified. See the repo-root
> [EVIDENCE_HIERARCHY.md](../EVIDENCE_HIERARCHY.md) §1.

---

# Phase 4.5 - Enhanced Prime Forecasting

## Overview
This phase builds on the initial predictive model by engineering multiple features from the recursive prime-wave function Xi(n):
- Amplitude |Xi(n)|
- First derivative of amplitude
- 5-point moving average of amplitude
- Phase angle arg(Xi(n))

A Random Forest classifier (100 trees) is used to predict primality, and performance is evaluated via ROC/AUC.

## Files
- `enhanced_prime_forecasting.py`: Script for feature generation, model training, and visualization.
- `phase4.5_prime_prediction_plot.png`: Scatter plot of actual (green) vs predicted (red) primes.
- `phase4.5_roc_curve.png`: ROC curve with AUC score.

## Instructions
1. Install dependencies:  
   ```
   pip install numpy matplotlib scikit-learn
   ```
2. Run the script:  
   ```
   python enhanced_prime_forecasting.py
   ```

## Next Steps
- Phase 5.0 will introduce **Recursive Predictive Feedback Loops**, where predictions inform the next iterative generation of Xi(n) features.

