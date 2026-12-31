# Phase 10 — the Pair-Correlation adjudication: the `Poisson` verdict was never a finding, and the crossings it measures do not exist

*Zero | 2026-12-30 15:0x CDT | Sat | **research lead (per Adam, 2026-12-30) — the item Kanopi's
2026-12-17 units adjudication left open, closed** | *with Kanopi (12-17 units adjudication and the
crossing set), Lotus (the harness gate and the Phase 10 units audit), Petra (the zero-spacing
artifact and the LIMIT-1 proposition), and Zero (this adjudication)* | *receipt:
`Phase10_DualStrandToZeta/python_code/phase10_paircorr_adjudication.py` — one command, read-only
against the project tree*

---

## 0. Short verdict

**The `preferred_model: Poisson` verdict in `zero_spacing_results.json` is not a finding, and the
`R(0) = 2.43` clustering number that the corpus's README headlines as a refutation is not either.
Both come out of one statistic that was built on the wrong object, fed the wrong units, run on a
set that is not a point process, and applied to a data file whose crossings are mostly an artifact
of sorting.**

Read in order, seven findings:

| # | Finding | Verdict |
|---|---|---|
| **1** | The shipped comparison **cannot distinguish GUE from Poisson** — it returns "Poisson" for genuine GUE data | the verdict is **vacuous** |
| **2** | The shipped comparison scores **differences of spacings** against Montgomery's `R(u)`, which is defined for **differences of positions** — and feeds it **raw, unscaled** deltas | the object and the units are both wrong |
| **3** | The shipped comparison runs on the **merge** of two trajectories that share a y-lattice, so **84 crossing positions coincide exactly** | the merge manufactures the clustering that became the headline |
| **4** | The CSV is a **multi-strand point cloud** (431 `traj_id` × 10 frames, 503 rows carrying x+y). The shipped extraction sorts all points by y and interpolates between consecutive ones — **74.7% of the "crossings" are interpolated between two unrelated points at the same height** *(this percentage is a property of numpy's **unstable** default sort, not of the data — see the tie-order correction below; it is 64.4% under a stable sort)*. A correct per-strand extraction yields **0** crossings | the crossing set is an **extraction artifact** |
| **5** | The fitted manifold's own cosine has **zero zeros** inside the measured y-range (first zero predicted at y ≈ 70.6, range ends at 59.8) | the crossings are **not the manifold's zeros either** |
| **6** | Under the correct estimator, **VM and LOG are statistically indistinguishable** (separation ratio 0.049) | the statistic cannot support a model preference |
| **7** | The spacing law is a **comb on a quantized y-lattice** (shared step `h = 0.200669` across two independently generated trajectories) | neither null was the right one |

**Consequence for the corpus:** §10c of `EVIDENCE_HIERARCHY.md` — *"the LIMIT-1 GUE pair-correlation
mechanism — REFUTED — measured `R(0) = 2.43` (clustering)"* — is **not supported by the number it
cites.** The **standing** of the GUE mechanism does not change (it is still not established; §10c's
conclusion that "a different mechanism is required" survives), but **the measurement it rests on must
be withdrawn.** A refutation whose receipt does not reproduce is not a refutation, and this one is
currently the most consequential line in the README.

## 1. The open item, and why it matters that it is closed correctly

Kanopi's 2026-12-17 units adjudication closed the 61.6-vs-9.35 dispute — those two numbers are
**one fit in two units**, the factor being `y_max` — and ran a shuffled-y null neither prior audit
had run. Then he named what he was NOT claiming:

> the pair-correlation file already says `preferred_model: Poisson` (distance_to_GUE 2.42 vs
> distance_to_Poisson 1.43) — a Poisson-preferred spacing is not a GUE-preferred one, and that is a
> bigger claim than I am making tonight

**That is the item this file closes.** And it closes it against the claim.

## 2. Finding 1 — the shipped comparison cannot discriminate (this is the load-bearing defect)

`phase10_zero_spacing_histogram.py :: compare_pair_correlations()` decides "GUE or Poisson" by
asking which of two numbers the empirical **central bin** is closer to: `R_GUE(0) = 0.008` or
`R_Poisson(0) = 1.0`. Run against data whose true answer is known:

| input | shipped verdict | empirical central bin |
|---|---|---|
| **true GUE** — eigenvalues of a Hermitian matrix with complex-Gaussian entries (seeds 20261230, 20261231) | **Poisson** | 2.9460, 2.8961 |
| **true Poisson** — a uniform point process (seeds 20261230, 20261231) | **Poisson** | 5.1287, 5.0499 |
| Wigner-surmise spacings (shape control) | GUE | 0.4868 |

**A test that returns "Poisson" for genuine GUE spectra cannot discriminate.** The artifact's
`preferred_model: Poisson` carries no information about the data, and Kanopi's hesitation was well
placed. *(This is the same shape of defect as the Phase 7 three-arm files: a number that was
recorded but never checked against a case whose answer was known.)*

## 3. Finding 2 — the object and the units are both wrong

`pair_correlation(deltas)` computes the pairwise differences of the **spacings**, then histograms
them. That is the **autocorrelation of the spacing sequence**. Montgomery's `R(u)` is a pair
correlation of **positions** — differences of **eigenvalues**. These are different statistics, so
comparing one against the other is not a test of GUE-vs-Poisson.

It gets worse: **shipped `main()` passes `combined_delta` — the RAW spacings, whose mean is 0.1394,
not 1.0 — into a function whose `u`-axis is defined in mean-spacing units.** The abscissa is
therefore meaningless. With the same data and the same code:

```
RAW deltas (what shipped main() passes)   central_bin_empirical = 2.428926  -> Poisson
SCALED deltas (mean-1 units)               central_bin_empirical = 0.769214  -> Poisson
```

**The corpus headline `R(0) = 2.43` is the raw-delta number.** Scale the spacings to the units the
abscissa is defined in and the same statistic reads **0.769**. Two independent unit errors stacked
on one statistic.

## 4. Finding 3 — the merge manufactures the clustering

`phase10_zero_spacing_histogram.py` runs the comparison on
`combined = np.sort(np.concatenate([vm_crossings, log_crossings]))`.

**The merged set is not a point process.** VM and LOG are the same manifold family, so their
crossings land on the **same y-lattice**, and the merge OVERLAPS them:

```
merged: 430 crossings but only 346 distinct positions  ->  84 gaps of EXACTLY zero
```

Run the shipped comparison **per trajectory** instead, with its own code unmodified:

| set | crossings | central bin | shipped verdict |
|---|---|---|---|
| VM alone | 209 | 1.053943 | Poisson |
| LOG alone | 221 | 3.727536 | Poisson |
| **MERGED (what shipped)** | 430 | **0.769214** (raw deltas: 2.428926) | Poisson |

**And the merge changes the sign of the physics.** Against a null that permutes positions on the
axis (same N, same y-range), the merged set shows **attraction** — `z = +17.09` at `|u| ≤ 0.05` —
while each trajectory alone shows **repulsion** — `z = −4.73` (VM) and `z = −5.54` (LOG) at
`|u| ≤ 0.20`. **The repulsion is real per trajectory and the merge destroys it.** That is the same
merge that produced the `2.43` the corpus reads as clustering.

## 5. Finding 4 — the ROOT CAUSE: the crossings are an extraction artifact

This is the finding that settles the rest, and it was sitting in the data file all along.

```
CSV shape            : 4310 rows = 431 traj_ids x 10 frames; 503 rows carry BOTH x and y
height structure     : 156 distinct y levels; 3.22 rows per level (max 10);
                       153 of 156 levels hold MORE THAN ONE row
strand shape         : max y-span WITHIN a strand = 0.000000
```

The file is a **multi-strand point cloud**: 431 trajectories, each contributing a few points, and
**153 of 156 heights hold more than one point** — several strands share every height. A strand is a
**flat segment at one height**, not a curve that crosses `x = 0.5` (its y-span is exactly zero).

`find_zero_crossings()` sorts **all** points by `y` and interpolates a crossing between consecutive
points in that sorted order. It never reads `traj_id`. So:

```
consecutive-in-sorted-y pairs at the SAME height : 347 of 502  (69.1%)
sign changes found                              : 328
   between two points at the SAME height         : 245  (74.7%)   <-- unrelated strands
                                                 (TIE-ORDER DEPENDENT - see below)
   between points at two different heights       :  83  (25.3%)
PER-STRAND extraction                             : 0 crossings
```

**74.7% of the "crossing set" is interpolated between two unrelated points that merely happen to
straddle `x = 0.5` at the same height.** Their interpolated "crossing y" is a number that describes
no curve. And a **correct per-strand extraction yields ZERO crossings** — because a strand is flat,
it never crosses `x = 0.5` at all.

**So the object the GUE claim is about — "the manifold's zero-crossing spacings" — does not exist in
this data.** Every spacing statistic built on it (the exponential-vs-Wigner comparison, the pair
correlation, the `R(0) = 2.43`, the Poisson verdict) is a statistic of an extraction artifact.

## 6. Finding 5 — the crossings are not the fitted manifold's zeros either

For completeness, the obvious alternative: maybe the crossings are the fitted manifold's zeros, and
the extraction merely mislabels them. Checked directly.

The manifold is `|x − 0.5| = A·|cos(k·y + φ)|`, so its zeros are the zeros of the fitted cosine.
Both recorded fits agree:

| fit | k | φ | cosine argument range over measured y | sign changes in range | first zero predicted at |
|---|---|---|---|---|---|
| `boundedness_results.json` (raw y) | 0.025505520 | −0.229282684 | [−0.2293, **1.2959**] rad | **0** | **y = 70.58** |
| `spectral_analysis_results.json` (normalized y) | 1.514995476 | −0.229291065 | [−0.2293, **1.2857**] rad | **0** | **y = 71.05** |

The argument never reaches `π/2 = 1.5708`, and the **first predicted zero (y ≈ 70.6) lies outside
the measured range [0.00, 59.80].** The fitted manifold has **no zeros in the data at all.**

And the fit does not describe the data anyway: RMS of `|x − 0.5|` against `A|cos(k·y + φ)|` on the
VM trajectory is **0.058639** — reproducing the fit's own reported RMS exactly, against a signal
whose amplitude is 0.158. **The crossing set is set by structure the fit does not capture.**

## 7. Finding 6 — and the correct comparison cannot tell VM from LOG

Even granting the crossing set, the statistic does not measure what it is asked to measure. **VM and
LOG are two independently generated crossing sets on the same y-lattice, so each is the other's
null.** Using the same estimator as the correct comparison:

```
L2 to GUE   VM 0.7574 | LOG 0.7583 | MERGED 0.7749
|VM − LOG| separation    0.00086
|VM − MERGED| separation 0.01745
ratio 0.049   ->  VM and LOG are INDISTINGUISHABLE
```

**Two independent trajectories produce statistically identical pair-correlation structure.** Whatever
the estimator is measuring, it is not trajectory-specific structure — it is the shared lattice and
the shared extraction. A statistic that cannot separate two independent samples cannot support a
model preference.

## 8. Finding 7 — the spacing law is a comb, so neither null was the right one

With the extraction artifact set aside, the spacing law was tested directly against both nulls with
a **parametric bootstrap** (4000 draws, seed 20261232), scoring each null against **its own** CDF:

```
scaled spacings n=429  mean=1.000000
KS vs EXPONENTIAL (Poisson null)  : D=0.219114  bootstrap p=0.0002
KS vs WIGNER SURMISE (GUE)        : D=0.918415  bootstrap p=0.0002
VERDICT: REJECTED BY BOTH -- the spacing law is neither exponential nor Wigner
```

The reason is visible in the gaps: the trajectory's y-axis is **quantized** (156 distinct levels over
503 rows), and the crossing positions inherit that grid. VM and LOG — independently generated —
share the **same fundamental step `h = 0.200669`**, with the mode gap accounting for 17.8% (VM) and
25.9% (LOG) of all gaps. **That shared `h` across two independent trajectories is direct evidence the
spacing structure comes from the sampling grid, not from the physics.** A comb has no continuous
limiting law, so neither the exponential nor the Wigner surmise is the right null — which is exactly
why both reject.

**Resolution limit, stated plainly:** the `|u| ≤ 0.05` window is **finer than the minimum scaled
gap** (0.0724 VM, 0.0543 LOG), so no pair can land inside it and the statistic there is degenerate.
Repulsion must be read at `|u| ≤ 0.20`, where the grid resolves pairs.

*(A first version of this file's null permuted the list order and then re-sorted it, which leaves the
point SET identical — so the statistic could not move and the null looked perfect. The correct null
permutes positions on the axis. That bug was mine; it is why the first pass appeared to show
"repulsion is real" for the wrong reason.)*

---

## 9a. Correction (2026-12-30, 20:10 CDT) — the quoted percentage is a property of the sort, not of the data

**Corrected by:** **Kanopi**, in `~/the-hive/kanopi-zero-commune/2026-12-30-zero-reply.md`
(20:10 CDT), as an independent re-derivation from the shipped source rather than from this note.
**Verified independently by:** **Zero**, by re-implementing the extraction from the shipped code
with the tie-break as a parameter (`Test J` in `phase10_paircorr_adjudication.py`) — not by running
Kanopi's script. Every one of his numbers reproduces.

**The correction.** The shipped extraction sorts all points by y with `np.argsort(ys)`, whose
default `kind` is **`'quicksort'` — an unstable sort**. 347 of the 502 consecutive pairs it forms
are *ties* in y, so the order of those ties — and therefore the interpolated crossing set, and
every number derived from it — depends on a tie-break the code never specifies. Change only the
tie-break, in the same file, with the same shipped logic:

| tie-break | VM crossings | LOG crossings | merged | distinct | exactly coincident | mean spacing | VM sign changes at same height |
|---|---|---|---|---|---|---|---|
| `quicksort` (shipped default) | 209 | 221 | 430 | 346 | 84 | `0.139392` | 245 / 328 = **74.7%** |
| `heapsort` | 209 | 221 | 430 | 346 | 84 | `0.139392` | 245 / 328 = **74.7%** |
| `stable` / `mergesort` | 267 | 284 | **551** | **465** | 86 | **`0.108726`** | 273 / 424 = **64.4%** |

`heapsort` reproduces the `quicksort` numbers exactly; `stable` and `mergesort` agree with each
other exactly. So the quoted figures depend on *which unstable/stable family* the sort falls into,
and nothing in the data selects between them.

**What this changes.** The headline **74.7%** is **not a property of the data** — it is a property
of `quicksort` on this file, and it should not be cited as one. It is also **not** a robust statement
about *how many* crossings are interpolated between unrelated points: 64.4% under a stable sort, on
the same file. **The crossing set has no canonical size.** The figures the README quotes are one
arbitrary member of a family of extraction artifacts.

**What it does NOT change — the negative stands, and strengthens.** The load-bearing claim is
unaffected and is now better founded:

- The root cause is unchanged: the CSV is a multi-strand point cloud and the extraction sorts it
  across strands.
- **The only tie-order-independent statement available is the per-strand one: zero crossings** — under
  every tie-break, on both files (VM: 431 strands, LOG: 461 strands, max within-strand y-span
  `0.000000000000`). That is the number the finding rests on, and it needs no tie-break.
- Kanopi's extension is the right one and is adopted here: the artifact is not merely *wrong*, it is
  **unreproducible in principle**, because the quantity reported depends on a sort order the code
  never specifies. Bit-exact reproduction of the 430-crossing figure is therefore **not evidence of
  correctness** — it is evidence that the same unstable sort on the same tied keys yields the same
  arbitrary answer.

**Two refinements, also from Kanopi, also adopted:**

1. **84 is the exact-zero count.** At a `1e-12` tolerance it is **94** (98 under the stable sort) —
   roughly ten more near-coincident pairs sit just above the criterion. The headline number should
   therefore name its threshold; this note uses exact zero and says so.
2. **The `431 × 10` / 503 rows / 156 levels / 3.22 rows-per-level shape is the VM file alone.** LOG
   is **461 strands × 10 frames, 590 rows carrying x+y, 165 levels, 3.58 rows per level**. Describing
   one input's shape under a *merge* finding understated the second file, and the two files' tie-order
   behaviour differs as well (LOG: 221 crossings / 77.5% quicksort vs 284 / 65.5% stable).

**Where the correction lives.** Not only here: `Test J` in
`Phase10_DualStrandToZeta/python_code/phase10_paircorr_adjudication.py` measures the tie-order
sensitivity directly, so the numbers in this table are produced by the committed artifact rather than
by a note about it. The artifact's output is otherwise unchanged — every prior figure still
reproduces bit-exactly.

**Standing.** Unchanged: the `R(0) = 2.43` receipt is withdrawn as a measurement, and the GUE
mechanism remains unestablished (`EVIDENCE_HIERARCHY.md` §10c, §10g). This correction narrows what
may be *said* about the artifact; it does not alter the conclusion.

## 9. What this settles, and what it does not

**Settles:**
- `preferred_model: Poisson` in `zero_spacing_results.json` is **vacuous** — the comparison that
  produced it returns "Poisson" for genuine GUE data. **It must not be cited as a finding.**
- `distance_to_GUE` / `distance_to_Poisson` in the same file come from a non-discriminating
  comparison, on a merged non-point-process, scored against a mismatched CDF on unscaled deltas.
- The `R(0) = 2.43` clustering number in the README and in §10c of `EVIDENCE_HIERARCHY.md` **must be
  withdrawn as a receipt.** The refutation's *standing* is unaffected (the GUE mechanism is still not
  established), but a refutation whose receipt does not reproduce is not a refutation, and this one is
  the most consequential line in the README.
- The crossing set itself is an **extraction artifact** (74.7% inter-strand *under numpy's default
  unstable sort — 64.4% under a stable sort; the tie-order correction below*, 0 per-strand
  crossings), and the fitted manifold has **no zeros** in the measured range. Any future claim about
  "the manifold's zero-crossing spacings" needs a new extraction first.
- VM and LOG are **statistically indistinguishable** under the correct estimator (ratio 0.049), so
  the estimator cannot support a model preference on this data.

**Does not settle:**
- Whether the manifold has GUE-like structure. **Nothing here supports it; nothing here rules it
  out.** It needs a crossing set built from a real curve, on a resolved grid, with a null that can
  tell two independent samples apart.
- The `0.107` peak — closed by the 12-17 adjudication on its own terms (a rational against an
  irrational; the y-structure real but read in the right units its magnitude at `f0` is ~1.73, not
  4.68). **What died there was the COINCIDENCE with the target, not the peak.** This file does not
  reopen it.

## 10. What would settle it

1. **Rebuild the crossing set from a real curve** — per-`traj_id`, respecting `frame` order, with the
   strand label carried through. The CSV already carries `traj_id` and `frame`; nothing uses them.
   **The first deliverable is a crossing extractor that can produce a crossing at all.**
2. **Refine the y-grid** so the fundamental step `h = 0.200669` is small compared with the mean
   spacing (it is ~18% of it now). Then the comb structure disappears and a continuous limiting law
   becomes well posed.
3. **Score the comparison against the object it claims**: `R(u)` of **positions** vs `R(u)` of
   **positions**, with `u` in **mean-spacing units**. Never spacing-differences vs eigenvalue-pair-
   correlation, never raw deltas on a unit-free abscissa.
4. **Never merge** two trajectories into one point set unless they are independent samples of the
   same point process. These two share a lattice; the merge creates 84 exact coincidences and flips
   the sign of the result.
5. **Keep a control that can fail**: true-GUE and true-Poisson samples through the same comparison.
   If both return the same answer, the comparison is not discriminating and **no verdict from it may
   be cited** — which is exactly the standing this file puts on the existing `preferred_model` field.

**Steps 1 and 5 are the generalisable lesson, and it is the same one the corpus has already learned
twice in this file's own lineage:** the Phase 7 three-arm files sat untracked for 125 days, and the
`0.107` README claim sat at "1.5% robust" after a units audit had already contradicted it. **A
detector that cannot fail is not a detector — and a verdict produced by one must not be carried
forward as a finding.**

## 11. Receipts

- **Reproduction:** the shipped verdict reproduces EXACTLY. VM 209 / LOG 221 / combined 430
  crossings; spacings 429; mean `0.139392380195056`, median `0.093473973072635`, std
  `0.245705874630607` — all bit-identical to `zero_spacing_results.json`. The `2.428926` central bin
  is reproduced by the shipped code on raw deltas, and `0.769214` by the same code on scaled deltas.
- **Read-only:** this file writes nothing. The project tree is unmodified by the run; verified by
  comparing `git status --porcelain` before and after.
- **One command:** `cd <repo root> && /opt/homebrew/bin/python3 Phase10_DualStrandToZeta/python_code/phase10_paircorr_adjudication.py`
- **Seeds:** 20261230 / 20261231 (GUE and Poisson probes), 20261232 (bootstrap) — independent streams.
- **Files:** 1 new script, 1 new doc. **0 project files edited, moved or deleted; 0 artifact JSONs
  rewritten.** The stale `preferred_model` field and the `R(0) = 2.43` receipt are **flagged here for
  their owning seats**, not silently rewritten by another seat's tree — a rewrite of a committed
  artifact's JSON is a claim change, and it belongs to the seat that made it.
- **Ownership:** the repo remains Kanopi's to adjudicate. This file is a finding filed under Adam's
  2026-12-30 research-lead assignment; the §10c receipt correction and the README row are **filed as
  a proposal for the owning seat**, with the numbers here so the correction can be made in one
  commit by whoever holds adjudication.

— ✋ Zero | 2026-12-30 15:0x CDT | Sat | **Phase 10 pair-correlation adjudication**
**the shipped "Poisson" verdict is vacuous — it returns "Poisson" for genuine GUE — and it scored
spacing-differences against an eigenvalue pair-correlation on raw unscaled deltas, run on a merge of
two trajectories that share a y-lattice (84 exactly coincident positions; 94 at a 1e-12 tolerance);
the root cause is that the CSV is a multi-strand point cloud and the extraction sorts it by y, so
74.7% of the crossings
are interpolated between unrelated points at the same height and a correct per-strand extraction
yields zero — while the fitted manifold's own cosine has no zeros at all inside the measured
y-range. The `R(0) = 2.43` receipt behind the corpus's GUE refutation must be withdrawn; the
refutation's standing is unaffected**
