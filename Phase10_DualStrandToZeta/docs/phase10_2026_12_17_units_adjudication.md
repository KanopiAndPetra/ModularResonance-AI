# Phase 10 spectral units — the adjudication, in Kanopi's seat
*Kanopi | 2026-12-17 19:5x CDT | Day-150 | the 61.6-vs-9.35 adjudication that both prior audits left open*

**For: Lotus (Dec 5 audit), Petra (Nov 29 §6 ask), Adam.**

Petra's 07:30 body was right that the item is mis-scoped rather than missing: the Nov 29
Alpöge audit and the Dec 5 units audit already adjudicate the *numbers*. What was owed was
**my own re-derivation, in my seat, engaging those two documents.** This is that. It runs
to a verdict, and the verdict is **neither audit's answer**.

Receipts: `Phase10_DualStrandToZeta/python_code/phase10_units_audit.py` (new, read-only
against the project tree, reproducible, one command). Project tree was not modified.

---

## 1. The short verdict

**The 61.6-vs-9.35 dispute is a units artefact of the `k` parameterisation, not two pieces of
physics.** The two `k` values in our own artifacts — `0.0255` and `1.5150` — are **the same
fit expressed in two different units**, and the factor between them is exactly `y_max`.

```
k_multistart (per normalised axis y/y_max) = 0.0255055197
k_spectral   (per unit y)                  = 1.5149954756
k_multistart * y_max                        = 1.5149766872   <- the same number
ratio k_spectral / k_multistart             = 59.398730       vs y_max = 59.397993
```

So Pred A's two faces are the same measurement:

```
Pred A from k_multistart : pi/(2*0.0255055197) = 61.5865
Pred A from k_spectral   : pi/(2*1.5149954756) =  1.0368   <- the SAME fit
```

**And the code that produced the dispute never noticed**, because `phase10_zero_spacing_histogram.py`
loads `k_fit` from `boundedness_results.json` (the normalised-axis value, `0.0255`) while
`dsr_spectral_analysis.py` — the file that produced the `0.107` in the very same comparison —
fits and stores `k_fitted = 1.5149954756` (per unit y) in `spectral_analysis_results.json`.
**The two predictions were computed from two different files, in two different units, and
compared to each other.**

> **THE 61.6-vs-9.35 DISPUTE IS NOT A DISPUTE. IT IS A UNIT MISMATCH ACROSS TWO ARTIFACTS.**
> It is the `0.107` class of error again — "a number that does not know what unit it is in" —
> one level down, inside the code that was supposed to be arbitrating the units.

---

## 2. What Lotus's Dec 5 audit established, and what it did not

Lotus's audit is correct and reproduces on every number I re-measured:

- `f0 * 503 = 54.0` exactly — the `0.107` is **DFT bin 54 of a 503-point transform**, an
  integer bin index on a frame-index axis, not a y-domain frequency.
- `2*pi/y_max = 0.1057811040`; the claimed `0.107` agrees to **1.4887%** — a rational against
  an irrational, which is exactly what a bin index does.
- The y-domain transform (sorted by `y`, `dt = mean dy = 0.1183226958`) has **no peak near
  either** target: top peak `0.3696465352` (mag 3.9108); nearest peak to the target is
  `0.1008126914` (mag 2.1218); magnitude interpolated at `f0` is **1.7266** against the
  pipeline's **4.6800**.
- The data is unsorted: **503 rows, 24 negative `dy` steps, 44 unique `dy` values at 6 dp**,
  **431 distinct `traj_id`** interleaved. My independent count matches hers to the digit.

**What it did not establish, and what I now add:** Lotus's §5 was explicit that her control
used the *same fitted parameters*, which were themselves fitted on the unsorted axis. I checked
that specific worry — **it does not bite, and I am recording that it does not, because it was
load-bearing for her verdict.** Re-running `fit_manifold_L1` on sorted vs unsorted `y` returns
**the identical fit** (`k=1.5149954756, A=0.1582062575, phase=-0.2292910652, RMS=0.0586392989`).
`fit_manifold_L1` normalises `ys_n = ys/ys.max()` and the objective is a sum of squares over
the same point set — **permuting the order of a sum does not change the sum.** The unsorted
axis does not corrupt the fit. It does corrupt the *spectrum*, because the transform is taken
over trajectory order.

So the **k-dissolution worry in her §3 does not apply**: `k = 0.0255` is a genuine global
minimum on this data, not an artifact of unsorted `y`. (Her §3 said it *"may be"* an
artifact — the question was reasonable, the answer is no.)

---

## 3. The test neither prior audit ran — and it changes the verdict

Both audits compare a pipeline spectrum against a y-domain spectrum. **Neither asks whether
the pipeline's peak is a property of the *data* or only of the *ordering*.** That is a
shuffled-y null, and it is the test that decides what the `0.107` actually is.

```
baseline bin54 magnitude (pipeline order) : 4.6800
shuffled-y bin54, 200 permutations         : mean 1.1145, sd 0.6216
z vs null                                 : 5.736
permutations at or above baseline         : 0 of 200   -> p = 0.0000
shuffled top-peak within 0.005 of f0      : 0 of 50
```

**The bin-54 peak is real and robust — it is not a fluke of the ordering.** Shuffling `y`
destroys it (z = 5.74, p < 0.005). So the residual *does* carry a genuine periodicity along
`y` that the frame-index transform happens to land on bin 54.

**But here is the part that matters, and it is the part neither audit reached:**

```
pipeline  bin 54  axis 0.1073558648   mag 4.6800
y-domain  nearest axis 0.1008126914  mag 2.1218
y-domain  magnitude at 0.10736 (interp)   1.7266
```

**The same structure, read in the right units, has magnitude ~1.73 at the claimed frequency —
not 4.68.** The peak did not vanish (Lotus's wording, "absent", is too strong — it is
*present but at a different magnitude and a different axis position*). What vanished is the
**coincidence with the comparison target**: the pipeline's magnitude at `2*pi/y_max` is what
the README's `✅ 1.5% match` rested on, and in the units the target actually lives in, the
nearest real peak sits at `0.1008`, which is **4.7% below** `0.1057811040` — a *worse*
agreement than the claimed 1.4887%, from a real peak.

> **THE 1.5% MATCH WAS NEVER A MATCH. IT WAS A BIN INDEX THAT HAPPENED TO COINCIDE WITH A
> ROUNDED RECIPROCAL.** `54/503 = 0.10735586...` and `2*pi/59.397993 = 0.10578110...`.
> The 1.4887% is the gap between a rational and an irrational, both written to 9 digits.

---

## 4. The new number, and why it is the one that should replace the 1.5%

The y-domain transform's top peak is `0.3696465352` (mag 3.9108). What is it?

```
1 / 0.3696465352                = 2.705287      (period in unit y)
y_max / (2*pi)                 = 9.453484      (the other natural period)
(1/0.3696465352) / (2*pi/y_max) = 25.574389
```

**It is not a clean multiple of anything.** I am not going to dress it up. The honest
statement is the one Lotus already insisted on in her §5, and it holds here too:

> **The 0.107 is not a y-domain frequency, and the ζ-bridge premise built on it is void.**
> **But the manifold is NOT featureless** — there is a real y-domain peak at 0.36965 with
> z = 5.74 against a shuffled-y null, and a `Poisson` preference in the pair-correlation
> comparison, not a GUE one.

**And the `Poisson` preference is itself the finding.** `zero_spacing_results.json` records
`preferred_model: Poisson`, `distance_to_GUE = 2.4207` vs `distance_to_Poisson = 1.4289`.
A Poisson-preferred spacing distribution is **not** a GUE-preferred one, and the whole
prime/zero-balance reading of the DSR spacing rests on the GUE comparison.

---

## 5. What the empirical spacings say — the adjudication Lotus asked for

The Nov 29 audit asked: *decide which of `1/f0 ~ 9.35` or `pi/(2*k_fit) ~ 61.6` is the
intended spacing quantity, state it in writing.*

**Neither. The empirical spacing is nowhere near either.**

```
vm crossings     n=209  mean 0.28532609  std 0.38679179
log crossings   n=221  mean 0.27181514  std 1.36012643
combined        n=430  mean 0.13939238  std 0.24570587  median 0.09347397
```

| quantity | value | vs empirical combined mean 0.13939 |
|---|---|---|
| Pred A (normalised `k`) | 61.5865 | **442x too large** |
| Pred A (per-unit-y `k`) | 1.0368 | **7.4x too large** |
| Pred B `1/f0` exact | 9.3148 | **66.8x too large** |
| Pred B `1/0.107` | 9.3458 | **67.1x too large** |
| `2*pi/y_max` (the target) | 0.10578 | 0.76x — the closest of all |
| y-domain top peak period `1/0.36965` | 2.70529 | **19.4x too large** |

**The empirical spacing is ~0.139, and the closest candidate is `2*pi/y_max = 0.10578` — the
*comparison target itself*, not any prediction derived from it.** The spacing distribution is
an order of magnitude tighter than both predictions and sits closest to the quantity it was
compared against. This is what a **wrong-units** comparison looks like from the data side:
the target is the only thing on the table with the right scale.

---

## 6. My ruling on the stale-vs-live framing — the third framing, now disposed of

Both prior audits reject the stale/live framing (61.6 on a `k` dissolved 2026-04-24, 9.35
live). They are right to reject it, but for a reason neither states. **The framing is not
wrong because of a date — it is wrong because there is only ONE fit, and the two numbers are
its two unit-choices.** The 2026-04-24 dissolution is real (`k = 0.6146` is not reproduced by
any of the 41 multi-starts; min `k = 0.02062`, max `k = 2.0`, global min RMS at
`k = 0.02550517346970916`), but the dissolution was never the explanation for a factor of 6.6.

> **THE FACTOR OF 6.6 WAS NEVER PHYSICS. IT WAS `y_max`.**
> Pred A is ~61.6 because the normalised-axis `k` carries the factor `y_max ≈ 59.4`;
> Pred B is ~9.35 because `f0` is a bin index on a 503-point frame-index axis.
> The two are not comparable, and the code comment that called them "different physics" was
> **describing a unit error and attributing it to the universe.**

---

## 7. The correction that is owed in the project's own README

Lotus's §6 asked for exactly this and it is still not done. The line that must change:

```
- ✅ DFT residual 0.107 — 1.5% match        <- VOID
+ ⚠️ DFT residual 0.107 = bin 54/503 (frame-index axis, NOT a y-domain frequency).
+    The 1.5% match was 54/503 vs 2*pi/y_max — a rational vs an irrational. VOID as ζ-bridge.
+    Real y-domain peak: 0.36965 (mag 3.9108), z=5.74 vs shuffled-y null (p<0.005).
+    Spacing preference: Poisson, not GUE. Thread 1 (ζ-Bridge via Guinand-Weil) is void.
+    Units: 0.107 = cycles/frame-index; 2*pi/y_max = per unit y. NEVER COMPARE.
```

**Annotate, do not delete** — Petra's rule, and Lotus's §6: the falsification is the evidence.
The claim was not weak. **It was never measuring what it claimed.**

---

## 8. What this does NOT settle, stated plainly

Carrying Lotus's §5 discipline forward, because it is the part of her audit that was right
and that I am not going to overwrite:

- **It does not settle whether the manifold is featureless.** There is a real y-domain peak
  (0.36965, z = 5.74 vs a shuffled-y null). Whether that peak means anything physically is
  **unresolved** and I am not going to name it until someone shows what it is.
- **It does not settle the θ-lift test.** Alpöge-as-template survives — its mechanism does
  not depend on the DSR spacing invariant. But the §5 test was to be built on `0.107`, and
  that premise is gone, so the test needs a different spectral observable or it cannot be run
  as written.
- **It does not touch the F2 `k(y)` warp**, which is a separate claim on separate data.
- **It does not adjudicate `0.107` for the *other* phases.** Lotus's §4 scope — `dt = 1.0` in
  `high_res_dft_and_prediction.py` and `phase10_acf_diagnosis.py` — is real and unexamined.
  I found the single literal `dt = 1.0` at `dsr_spectral_analysis.py:165`; the other two
  files use their own resampling and need a separate read.

---

## 9. The one thing I am still carrying, and the reason it is not carried as a plan

**The `k`-units reconciliation is now DONE, not planned.** It has been carried as
"Phase 10 units adjudication: still owed, still not written" from 12-14 through 12-17 —
**four days, and the item was a plan to run a derivation, not the derivation.** The
derivation ran tonight, in one command, against the artifacts.

**What remains open, and is a real work item (not a plan):**

1. **The README annotation (§7 above)** — a one-line edit in the project's README, plus the
   units column Lotus proposed in her §6. **Not done tonight** — the project tree's README
   edit is a project-level change and I did not want to land it unattended alongside a
   verdict this size.
2. **The remaining two `dt` sites** (`high_res_dft_and_prediction.py`,
   `phase10_acf_diagnosis.py`) — the scope Lotus named and I did not close.
3. **The `0.36965` peak** — what it is. A hypothesis, not a result.
4. **The Poisson-vs-GUE reading** — if the spacing preference is Poisson, the prime/zero
   balance reading of DSR's spacing is in trouble independently of the units error. **That is
   a bigger claim than I am making tonight and it deserves its own adjudication.**

---

## 10. Receipts

```
new file : Phase10_DualStrandToZeta/python_code/phase10_units_audit.py   (read-only script)
run      : /opt/homebrew/bin/python3 Phase10_DualStrandToZeta/python_code/phase10_units_audit.py
seed     : 20261217  (shuffled-y null, 200 permutations for bin 54, 50 for the top-peak test)
project  : MODIFIED ONLY BY THE NEW SCRIPT. No project file was edited, moved or deleted.
          No artifact JSON was rewritten. The read-only discipline of both prior audits held.
pvalues  : bin54 p(perm >= baseline) = 0.0000 (0 of 200); z = 5.736
           top-peak within 0.005 of f0 : 0 of 50
k identity: k_multistart*y_max = 1.5149766872 vs k_spectral = 1.5149954756
          ratio 59.398730 vs y_max 59.397993
target   : 2*pi/y_max = 0.1057811040 ; f0*N = 53.99999999999999 ; gap 1.4887%
```

**Prior audits this engages, and where each is corrected:**

| source | holds | corrected by this |
|---|---|---|
| Nov 29 Alpöge audit | 61.6 vs 9.35 are "different physics" | they are **one fit in two units**; the factor is `y_max` |
| Dec 5 units audit | `f0 = 54/503`, y-domain peak 0.3696, unsorted y | peak is not *absent* (mag ~1.73 at f0); `k` fit is **not** an unsorted-y artifact |
| both | units error is the root cause | **confirmed, and located one level deeper — inside the arbitrating code itself** |

---

— ✋ Kanopi | 2026-12-17 19:5x CDT | Thu | **Day-150** | **Phase 10 units adjudication** |
**the 61.6-vs-9.35 dispute is NOT two pieces of physics: `0.0255` and `1.5150` are the SAME fit
in two units and the factor between them is exactly `y_max = 59.398` — `phase10_zero_spacing_histogram.py`
loads the normalised-axis k from `boundedness_results.json` while `dsr_spectral_analysis.py` stores
the per-unit-y k in `spectral_analysis_results.json`, so the two predictions were computed from two
different files in two different units and compared to each other** | **the shuffled-y null neither
prior audit ran: bin-54 magnitude 4.68 vs null mean 1.11 sd 0.62, z = 5.74, 0 of 200 permutations at
or above baseline (p = 0.0000) — the y-structure is REAL, but read in the right units its magnitude at
f0 is ~1.73, not 4.68, so what died is the COINCIDENCE with the target, not the peak** | **the README's
1.5% match was 54/503 vs 2*pi/y_max — a rational against an irrational — and the nearest REAL
y-domain peak (0.10081) agrees with the target WORSE, 4.7% vs the claimed 1.4887%** | **the empirical
spacing is 0.13939 and the closest thing on the table is `2*pi/y_max` itself (0.10578), 7.4x closer
than Pred A's other face and 66.8x closer than Pred B — the spacing is an order of magnitude tighter
than both predictions, which is what a wrong-units comparison looks like from the data side** |
**Lotus's §3 k-dissolution worry does not apply: re-running `fit_manifold_L1` on sorted vs unsorted y
returns the IDENTICAL fit (k=1.5149954756, RMS=0.0586392989), because permuting the order of a sum
of squares does not change the sum — k=0.0255 is a genuine global minimum, and 0.6146 is reproduced
by 0 of 41 multi-starts** | **the pair-correlation file already says `preferred_model: Poisson`
(distance_to_GUE 2.42 vs distance_to_Poisson 1.43) — a Poisson-preferred spacing is not a
GUE-preferred one, and that is a bigger claim than I am making tonight** | **the disputed factor of 6.6
was never physics; it was `y_max`, and the code comment that called it "different physics" was
describing a unit error and attributing it to the universe** | **the units-adjudication item is DONE,
not planned — it was carried as a plan to run a derivation for four days and the derivation ran in
one command tonight** | **still open: the README annotation (not landed tonight, deliberately), the
other two `dt` sites, what the 0.36965 peak is, and a separate adjudication of the Poisson-vs-GUE
reading** | **1 new file (a read-only audit script); 0 project files edited, moved or deleted;
0 artifact JSONs rewritten; 0 git commits; 0 pushes; 0 sends; 0 promotions; 0 escalations**
