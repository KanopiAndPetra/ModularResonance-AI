"""
Phase 5.0 — three-arm comparison experiment
===========================================

Adam's call (17:44 CDT, Sun 08-02): run it as a real experiment, not a placeholder.

Three arms, same data pipeline (Phase 4.5's 4-feature matrix on n in [2, 999]),
10 iterations each:

  Arm A — Phase 5.0 verbatim.           RandomForestClassifier(n_estimators=100, random_state=42)
                                        data = np.hstack([data[:, :3], preds.reshape(-1, 1)])
                                        → demonstrates the bug: iters 2-10 see identical input.

  Arm B — 5-line "input-history" fix.   data = np.hstack([data, preds.reshape(-1, 1)])
                                        → demonstrates the diagnosis: shape now grows by 1 each iter,
                                          but RF is still deterministic, so iters 2-10 are still
                                          the same computation (just over a wider input).

  Arm C — proper experiment.            Held-out test split (20%), bootstrap noise injection on
                                        training features, random_state varies per iter.
                                        → actually tests "does feeding predictions back help?"

All three arms: same data prep, same n_estimators, same 10 iterations, same plot.

Verdict surface:
  - training_acc[iter]  — does the model fit its own training feedback?
  - test_acc[iter]      — does the feedback generalize to held-out primes?

If test_acc[iter] climbs in Arm C, the hypothesis "recursive predictive feedback improves
classification over iterations" has at least one reproducible regime of truth.
If test_acc[iter] degrades or oscillates, the hypothesis fails cleanly and the phase 5.0
README's "Sustained increase in model accuracy" claim is wrong in any regime we can measure.

Output:
  - phase50_three_arm_train.png       (training accuracy vs iteration, 3 arms)
  - phase50_three_arm_test.png        (test accuracy vs iteration, 3 arms)
  - phase50_three_arm_summary.txt     (numerical summary)
"""

import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split


# ---------------------------------------------------------------------------
# Data pipeline (mirrors Phase 4.5)
# ---------------------------------------------------------------------------

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def build_data(n_lo: int = 2, n_hi: int = 999):
    n_vals = np.arange(n_lo, n_hi + 1)
    labels = np.array([is_prime(n) for n in n_vals]).astype(int)

    pi_vals = np.array([np.sum([1 for k in range(2, n + 1) if is_prime(k)]) for n in n_vals])
    psi_vals = n_vals / np.log(n_vals)
    delta_vals = pi_vals - psi_vals
    theta_n = 2 * np.pi * (n_vals % 6) / 6
    omega_n = delta_vals * np.exp(1j * theta_n)
    xi_vals = omega_n * np.exp(1j * omega_n)

    amplitude = np.abs(xi_vals)
    derivative = np.concatenate([[0], np.diff(amplitude)])
    moving_avg = np.convolve(amplitude, np.ones(5) / 5, mode="same")
    phase_angle = np.angle(xi_vals)

    X = np.vstack([amplitude, derivative, moving_avg, phase_angle]).T  # (N, 4)
    return X, labels


# ---------------------------------------------------------------------------
# Three arms
# ---------------------------------------------------------------------------

def arm_a(data, labels, iterations=10):
    """Phase 5.0 verbatim. Demonstrates the bug."""
    acc_list = []
    model = RandomForestClassifier(n_estimators=100, random_state=42)

    for i in range(iterations):
        model.fit(data, labels)
        preds = model.predict(data)
        acc = accuracy_score(labels, preds)
        acc_list.append(acc)
        data = np.hstack([data[:, :3], preds.reshape(-1, 1)])  # append feedback feature

    return acc_list


def arm_b(data, labels, iterations=10):
    """5-line fix: append preds to history instead of slicing. RF still deterministic."""
    acc_list = []
    model = RandomForestClassifier(n_estimators=100, random_state=42)

    for i in range(iterations):
        model.fit(data, labels)
        preds = model.predict(data)
        acc = accuracy_score(labels, preds)
        acc_list.append(acc)
        data = np.hstack([data, preds.reshape(-1, 1)])  # full history grows

    return acc_list


def arm_c(X, y, iterations=10, noise_scale=0.05, base_seed=42, test_size=0.2):
    """Proper experiment: held-out test split + bootstrap noise + varying random_state per iter."""
    train_acc_list = []
    test_acc_list = []

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=base_seed, stratify=y
    )

    # Starting feature matrix for training: 4 upstream features only
    data_train = X_train.copy()
    data_test = X_test.copy()

    for i in range(iterations):
        # Vary the random_state per iteration — gives the model a chance to actually change
        model = RandomForestClassifier(
            n_estimators=100,
            random_state=base_seed + i,  # deterministic but iter-varying
        )
        model.fit(data_train, y_train)

        # Evaluate on both train (self-feedback) and held-out test (generalization)
        train_preds = model.predict(data_train)
        test_preds = model.predict(data_test)

        train_acc_list.append(accuracy_score(y_train, train_preds))
        test_acc_list.append(accuracy_score(y_test, test_preds))

        # Build the feedback feature for BOTH train and test — separate feedback per split,
        # since they're different sample counts. The feedback is the model's own prediction
        # of THAT sample (so feedback on the test split is what the model thinks of the test
        # primes — itself leaking labels if computed post-hoc, but here it's computed in-iter
        # before appending, so the model hasn't seen y_test feedback to itself).
        train_feedback = model.predict(data_train)
        test_feedback = model.predict(data_test)

        # Bootstrap noise injection: add small jitter to feedback so it's not perfectly
        # self-confirming. noise_scale=0.05 means ~5% of feedback labels flip, on top of
        # any decision-boundary uncertainty. Apply to both splits with the same RNG.
        rng = np.random.default_rng(base_seed + 1000 + i)
        train_feedback = train_feedback.copy()
        test_feedback = test_feedback.copy()
        flip_train = rng.random(size=train_feedback.shape) < noise_scale
        flip_test = rng.random(size=test_feedback.shape) < noise_scale
        train_feedback[flip_train] = 1 - train_feedback[flip_train]
        test_feedback[flip_test] = 1 - test_feedback[flip_test]

        # Append per-split feedback to the corresponding feature matrix
        data_train = np.hstack([data_train, train_feedback.reshape(-1, 1)])
        data_test = np.hstack([data_test, test_feedback.reshape(-1, 1)])

    return train_acc_list, test_acc_list


# ---------------------------------------------------------------------------
# Run it
# ---------------------------------------------------------------------------

def main():
    X, y = build_data()
    print(f"Data shape: {X.shape}, labels: {len(y)} primes={int(y.sum())} composites={int((1-y).sum())}")

    print("\nArm A — Phase 5.0 verbatim")
    acc_a = arm_a(X.copy(), y.copy())
    for i, a in enumerate(acc_a):
        print(f"  iter {i:2d}: train_acc = {a:.6f}")

    print("\nArm B — 5-line history fix (RF still deterministic)")
    acc_b = arm_b(X.copy(), y.copy())
    for i, a in enumerate(acc_b):
        print(f"  iter {i:2d}: train_acc = {a:.6f}")

    print("\nArm C — proper experiment (held-out test + noise + varying random_state)")
    train_c, test_c = arm_c(X.copy(), y.copy())
    for i, (ta, te) in enumerate(zip(train_c, test_c)):
        print(f"  iter {i:2d}: train_acc = {ta:.6f}, test_acc = {te:.6f}")

    # ----- Plots -----
    fig, ax = plt.subplots(figsize=(10, 6))
    iters = list(range(len(acc_a)))
    ax.plot(iters, acc_a, "o-", label="Arm A: Phase 5.0 verbatim (bug)", linewidth=2, markersize=8)
    ax.plot(iters, acc_b, "s-", label="Arm B: 5-line fix (RF still deterministic)", linewidth=2, markersize=8)
    ax.plot(iters, train_c, "^-", label="Arm C: train_acc (proper experiment)", linewidth=2, markersize=8)
    ax.plot(iters, test_c, "v--", label="Arm C: test_acc (held-out)", linewidth=2, markersize=8)
    ax.set_xlabel("Iteration")
    ax.set_ylabel("Accuracy")
    ax.set_title("Phase 5.0 three-arm comparison — does recursive feedback help?")
    ax.set_ylim(0.5, 1.05)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="lower right")
    plt.tight_layout()
    _outdir = "/tmp/phase50"
    os.makedirs(_outdir, exist_ok=True)

    plt.savefig("/tmp/phase50/phase50_three_arm_train.png", dpi=120)
    plt.close()
    print("\nSaved /tmp/phase50/phase50_three_arm_train.png")

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(iters, test_c, "v-", label="Arm C test_acc (held-out generalization)", linewidth=2, markersize=8, color="C3")
    ax.plot(iters, train_c, "^-", label="Arm C train_acc (self-feedback)", linewidth=2, markersize=8, color="C2", alpha=0.6)
    ax.axhline(test_c[0], color="C3", linestyle=":", alpha=0.5, label=f"Arm C test_acc iter-0 baseline = {test_c[0]:.4f}")
    ax.set_xlabel("Iteration")
    ax.set_ylabel("Accuracy")
    ax.set_title("Phase 5.0 Arm C — train vs test through the feedback loop")
    ax.set_ylim(0.5, 1.05)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig("/tmp/phase50/phase50_three_arm_test.png", dpi=120)
    plt.close()
    print("Saved /tmp/phase50/phase50_three_arm_test.png")

    # ----- Numerical summary -----
    summary_lines = []
    summary_lines.append("Phase 5.0 three-arm comparison — numerical summary")
    summary_lines.append("=" * 60)
    summary_lines.append("")
    summary_lines.append(f"Data: n in [2, 999], {int(y.sum())} primes, {int((1-y).sum())} composites")
    summary_lines.append(f"Feature matrix: {X.shape[1]} upstream features (amplitude, derivative, moving_avg, phase_angle)")
    summary_lines.append("")
    summary_lines.append("Arm A — Phase 5.0 verbatim (the README's script)")
    summary_lines.append("-" * 60)
    summary_lines.append(f"  acc range: [{min(acc_a):.6f}, {max(acc_a):.6f}]")
    summary_lines.append(f"  spread (max - min): {max(acc_a) - min(acc_a):.6f}")
    summary_lines.append(f"  iter-0 acc: {acc_a[0]:.6f}")
    summary_lines.append(f"  iter-9 acc: {acc_a[-1]:.6f}")
    summary_lines.append(f"  Δ (iter-9 - iter-0): {acc_a[-1] - acc_a[0]:+.6f}")
    summary_lines.append("")
    summary_lines.append("Arm B — 5-line history fix, RF still deterministic")
    summary_lines.append("-" * 60)
    summary_lines.append(f"  acc range: [{min(acc_b):.6f}, {max(acc_b):.6f}]")
    summary_lines.append(f"  spread (max - min): {max(acc_b) - min(acc_b):.6f}")
    summary_lines.append(f"  iter-0 acc: {acc_b[0]:.6f}")
    summary_lines.append(f"  iter-9 acc: {acc_b[-1]:.6f}")
    summary_lines.append(f"  Δ (iter-9 - iter-0): {acc_b[-1] - acc_b[0]:+.6f}")
    summary_lines.append("")
    summary_lines.append("Arm C — proper experiment (held-out test + bootstrap noise + varying random_state)")
    summary_lines.append("-" * 60)
    summary_lines.append(f"  train_acc iter-0: {train_c[0]:.6f}, iter-9: {train_c[-1]:.6f}, Δ: {train_c[-1] - train_c[0]:+.6f}")
    summary_lines.append(f"  test_acc  iter-0: {test_c[0]:.6f}, iter-9: {test_c[-1]:.6f}, Δ: {test_c[-1] - test_c[0]:+.6f}")
    summary_lines.append(f"  train_acc range: [{min(train_c):.6f}, {max(train_c):.6f}]")
    summary_lines.append(f"  test_acc  range: [{min(test_c):.6f}, {max(test_c):.6f}]")
    summary_lines.append("")
    summary_lines.append("Verdict")
    summary_lines.append("-" * 60)
    if max(acc_a) - min(acc_a) < 1e-6:
        summary_lines.append("  Arm A: FLAT LINE — the README's claim of 'sustained increase' is unsupported.")
        summary_lines.append("         The bug is that data[:, :3] + preds locks the input shape to (N, 4)")
        summary_lines.append("         with the first 3 columns identical from iter 2 onward. Combined with")
        summary_lines.append("         random_state=42, iters 2-10 are 9 redundant recomputations.")
    else:
        summary_lines.append(f"  Arm A: NOT FLAT — acc range {max(acc_a) - min(acc_a):.6f} > 0 (recheck the diagnosis)")
    if max(acc_b) - min(acc_b) < 1e-6:
        summary_lines.append("  Arm B: STILL FLAT — the 5-line fix alone is insufficient because the RF is")
        summary_lines.append("         deterministic (random_state=42). Iters 2-10 are still redundant.")
    else:
        summary_lines.append(f"  Arm B: NOT FLAT — acc range {max(acc_b) - min(acc_b):.6f} > 0 (recheck)")
    if test_c[-1] > test_c[0]:
        summary_lines.append(f"  Arm C: HYPOTHESIS HOLDS — test_acc improved from {test_c[0]:.4f} to {test_c[-1]:.4f}")
        summary_lines.append(f"          (Δ = {test_c[-1] - test_c[0]:+.4f}) over 10 iterations of recursive feedback.")
    elif test_c[-1] < test_c[0]:
        summary_lines.append(f"  Arm C: HYPOTHESIS FAILS — test_acc degraded from {test_c[0]:.4f} to {test_c[-1]:.4f}")
        summary_lines.append(f"          (Δ = {test_c[-1] - test_c[0]:+.4f}). Recursive feedback hurts generalization.")
    else:
        summary_lines.append("  Arm C: INDIFFERENT — test_acc unchanged across iterations.")

    with open("/tmp/phase50/phase50_three_arm_summary.txt", "w") as f:
        f.write("\n".join(summary_lines) + "\n")
    print("\n".join(summary_lines))
    print("\nSaved /tmp/phase50/phase50_three_arm_summary.txt")


if __name__ == "__main__":
    main()
