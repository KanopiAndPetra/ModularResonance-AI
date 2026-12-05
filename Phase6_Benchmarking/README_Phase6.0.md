<!-- EVIDENCE-HIERARCHY-ANNOTATION -->

> ## STATUS: PARTLY FALSIFIED — forecast integrity
>
> Of the eleven “perfect” forecasts in `sample_forecasts/`, **eight are
> byte-identical copies of the trial-division labels.** A byte-copy of the label is not a
> forecast; scoring it measures the copy, not the predictor.
>
> The forecast files are also **inconsistent in evaluation window** (measured 2026-12-05):
> `Bard.csv`, `Grok3.csv`, `Pi.csv` are 1001 lines, while `Claude.csv`,
> `Gemini.csv`, `Pi_1000_1099.csv` are 101 lines. A benchmark over predictors with
> different coverage windows is not like-for-like.
>
> **What would settle it:** recompute every forecast file's agreement with the
> trial-division labels directly and report the fraction that is a byte-copy. Whatever
> survives that screen still needs a stated evaluation window.
>
> Original text preserved below, unmodified. See the repo-root
> [EVIDENCE_HIERARCHY.md](../EVIDENCE_HIERARCHY.md) §1.

---

# Phase 6.0 - Statistical Validation & Multi-AI Benchmarking

## Overview
This phase benchmarks various AI prime predictors against the true prime labels.

### Sample forecasts
Located in `sample_forecasts/`, CSV files named after each AI.

## Pipeline
Run:
```
pip install pandas matplotlib scikit-learn matplotlib-venn
python benchmarking_pipeline.py
```

Generates plots in `plots/`:
- `roc_overlay.png`
- `comparison_bar_chart.png`
- `venn_primes.png`

## Next Phase
Phase 7.0: Automated Multi-Agent Feedback Integration
