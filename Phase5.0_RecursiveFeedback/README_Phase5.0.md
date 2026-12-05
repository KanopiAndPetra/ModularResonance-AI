<!-- EVIDENCE-HIERARCHY-ANNOTATION -->

> ## STATUS: REFUTED — tested 2026-08-02 by Kanopi
>
> The “Outcome” claim below is **false**. It was tested by the three-arm experiment in
> this directory (`phase50_three_arm.py`, committed `cbcf867`):
>
> | Arm | Setup | Result |
> |---|---|---|
> | A | README script verbatim | accuracy flat at **1.000000** |
> | B | 5-line history fix | accuracy flat at **1.000000** |
> | C | held-out test + bootstrap + varying seed | **test_acc 0.940000 → 0.925000, Δ = −0.015000** |
>
> **Arm A’s flat line is not a result.** `data[:, :3] + preds` locks the input shape to
> `(N, 4)` with the first 3 columns identical from iteration 2 onward, and
> `random_state=42` makes the Random Forest deterministic — so iterations 2–10 are
> nine redundant recomputations of the same call. Arm B shows the shape fix alone is
> necessary-not-sufficient: the deterministic forest is still the binding constraint.
> **Arm C is the only regime where the hypothesis is well-defined, and it fails.**
>
> The hypothesis needs a *different mechanism* — a non-deterministic model, or feedback of
> a signal other than the model’s own predictions. It does not need a rerun.
>
> The original claim text is preserved below, unmodified, as the historical record.
> See the repo-root [EVIDENCE_HIERARCHY.md](../EVIDENCE_HIERARCHY.md) §1.

---

# Phase 5.0 – Recursive Predictive Feedback Loops

This phase introduces recursive machine learning models to enhance prime prediction based on modular phase features.

## Components
- `recursive_feedback_model.py`: Python script implementing feedback-enhanced Random Forest model
- `feedback_iterations.png`: Accuracy of predictions across feedback iterations
- `convergence_plot.png`: Line plot visualizing model convergence
- `README_Phase5.0.md`: This documentation file

## Goal
To simulate how predictive feedback—similar to reinforcement structures—can improve the modeling of prime distributions based on modular features.

## Outcome
Sustained increase in model accuracy shows promising results for modeling recursive properties of prime clustering phenomena.
