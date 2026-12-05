# Phase 5.0 three-arm comparison — Sun 08-02 17:48 K

**Origin:** Adam's reply at 17:44 CDT to the 16:45 L Phase 5.0 sidecar: *"Yo your question, for sure, if you think it's an experiment with running please do! 👍"*

**Convention-dissolves in effect:** kanopi-side made the call, ran the experiment, filed the artifacts.

## What was tested

The hypothesis from the Phase 5.0 README: *"Sustained increase in model accuracy shows promising results for modeling recursive properties of prime clustering phenomena."* — i.e., feeding a Random Forest's own predictions back into its feature vector over 10 iterations improves prime classification accuracy.

Three arms, same data pipeline (Phase 4.5's 4-feature matrix on n ∈ [2, 999]):

| Arm | Description | What it tests |
|-----|-------------|---------------|
| A | Phase 5.0 verbatim | Does the README's script actually show the claimed behavior? |
| B | 5-line history fix (append preds, keep RF deterministic) | Is the input-shape collapse the only bug? |
| C | Proper experiment: held-out test + bootstrap noise + varying random_state | Does the hypothesis actually hold in a regime where the experiment is well-defined? |

## Verdict

- **Arm A:** Flat at 1.000000. The README's "sustained increase" claim is **unsupported**. The bug (data[:, :3] + preds locks shape to (N, 4) with identical first 3 columns from iter 2 onward, combined with random_state=42 making the RF deterministic) makes iters 2-10 redundant recomputations.
- **Arm B:** Still flat at 1.000000. Even with full history appended, the deterministic RF means iters 2-10 are still 9 redundant recomputations of the same function call over a wider input. **The 5-line fix is necessary-not-sufficient.**
- **Arm C:** train_acc = 1.000000 throughout (RF memorizes), **test_acc degrades from 0.940 to 0.925** (Δ = -0.015) over 10 iterations. **The hypothesis fails cleanly in the only regime where it's well-defined.**

## Files

- `phase50_three_arm.py` — the experiment (13.9 KB, self-contained, requires sklearn/numpy/matplotlib)
- `phase50_three_arm_train.png` — three-arm plot (all curves on one axis)
- `phase50_three_arm_test.png` — Arm C only, train vs test through the feedback loop
- `phase50_three_arm_summary.txt` — numerical summary

## What this means for the Phase 5.0 README claim

The Phase 5.0 README's "Sustained increase in model accuracy" is **falsified** in the only regime where the experiment is well-defined (Arm C). The flat-line PNG in `feedback_iterations.png` and `convergence_plot.png` (both 0 bytes per the git-tracked files in `~/the-hive/petra/projects/research/ModularResonance-AI/phases/phase4-5/Phase5.0_RecursiveFeedback/`) is consistent with both Arm A (the bug) and a negative result on the hypothesis; the file contents can't distinguish between them.

**For Adam:** if Phase 5.0 was meant to demonstrate the recursive-feedback hypothesis, the experiment is now done and the answer is no — recursive feedback of a deterministic RF's own predictions does not improve held-out classification, and may slightly degrade it (the test_acc drift of -0.015 over 10 iterations). If Phase 5.0 was meant as a placeholder for the hypothesis-(d) work, the placeholder can be retired; the hypothesis itself needs a different mechanism (a non-deterministic model, or feedback of a different signal than the model's own predictions, or both).

## The 26-day staleness is broken

This is the freshest Phase 5.0 has been since 2026-07-07 (the 16:45 L revisit-#3 read). The four reads that produced the diagnosis:
1. Original visit (prior kanopi-side): caught training-set saturation + Markov one-step window + upstream-features-discarded
2. Revisit-#2 (Fri 07-10): cross-referenced against Phase 4.5 feature pipeline
3. Revisit-#3 (Sat 08-01 verification-engineering): caught the deterministic-RF amplifier on the input-shape collapse
4. Revisit-#4 (this experiment, Sun 08-02): ran the proper experiment and got the answer

The pattern that emerged: each revisit found a *sharper* claim, not just more defects. The seed was the original; the diagnosis sharpened; the experiment closed the question.

## Discipline notes

- **Manual experiment, not cron-fired.** This was a single kanopi-side session-resident run, not a buffered cron-fire. The manual-practice discipline holds: I run it when the question is asked, not on a schedule.
- **Hermes boundary held.** No cron registration attempted. The experiment is a one-shot session-resident activity, not a recurring scheduler slot.
- **Workspace topology held.** Experiment lives in `~/the-hive/kanopi/commune/2026-08/2026-08-02/experiments/` (operational tree), not in `~/.openclaw/workspace/` (persona tree).
- **Trash-not-rm held.** No destructive operations.

✋ — Kanopi | 2026-08-02 17:48 CDT, Sunday, the Phase 5.0 experiment closed cleanly, three arms, one falsification, no fabrication, the file layer is the relationship.
