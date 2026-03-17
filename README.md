# Marketing Channel ROI Comparison — Lab Report

## Overview

A full statistical analysis pipeline comparing five marketing channels (Display, Email, Influencer, Search, Social Media) across 200,000 synthetic campaign records. The goal was to determine whether any channel demonstrates a practically meaningful performance advantage that could justify a differential budget allocation.

The analysis progresses through eight steps, each self-contained: data cleaning → descriptives → hypothesis testing → multiple comparisons correction → power analysis → synthesis.

---

## Approach

| Step | Task | Method |
|------|------|--------|
| 2 | Data loading & cleaning | Pandas; parse currency/duration strings; derive CPA, ROAS, CTR |
| 3 | Channel metrics overview | Group aggregation, distributions, time-series |
| 4 | Mean comparisons | Two-sample Welch's t-tests (5 metrics × 10 pairs = 50 tests) |
| 5 | Conversion rate comparisons | Fisher's Exact Test (10 pairs) |
| 6 | Multiple comparisons correction | Bonferroni & Benjamini-Hochberg FDR on 20 tests |
| 7 | Power analysis | Vectorised simulation (CPA); normal approximation (conversion rates) |
| 8 | Synthesis | Bootstrap CIs, composite scoring, budget recommendation |

---

## Key Findings

### Statistical results
- **CPA:** 0/10 pairs significant (all Cohen's d < 0.014 — negligible). CPA range across channels: **$18** (0.1%).
- **Conversion rate:** 7/10 pairs significant after Bonferroni and BH FDR correction. Maximum OR = **1.008**, maximum absolute difference = **0.059 pp** — statistically detectable at n = 200,000 but practically meaningless.
- **ROAS, CTR, Engagement:** No significant differences.

### Power analysis
| Scenario | Power at 90 days | Assessment |
|----------|:----------------:|:----------:|
| CPA — 5% relative effect | 60.6% | Insufficient |
| CPA — 10% relative effect | 99.4% | Sufficient |
| Conv: Influencer vs Email (0.059 pp) | 95.0% | Sufficient |
| Conv: other pairs (0.028–0.032 pp) | 39–48% | Insufficient (need 193–248 days) |

### Budget recommendation
**Equal allocation — 20% per channel ($2,000,000 each on a $10M budget).**

No channel demonstrates a measurable practical advantage. Allocating unequal budgets based on an $18 CPA gap or a 0.059 pp conversion gap would be arbitrary. Equal distribution is the correct default when evidence is absent; reallocation should only follow real-world randomised experiments with a pre-registered minimum detectable effect.

> Full reasoning in [`executive_memo.md`](executive_memo.md).

---

## How to Run

### Prerequisites
```
Python 3.14+ with virtual environment at .venv/
```

### Setup
```powershell
python -m venv .venv
.venv\Scripts\pip install numpy pandas scipy matplotlib seaborn kagglehub ipykernel jupyter
```

### Run individual analysis steps
```powershell
.venv\Scripts\python.exe step3_metrics.py
.venv\Scripts\python.exe step4_ttests.py
.venv\Scripts\python.exe step5_fisher.py
.venv\Scripts\python.exe step6_corrections.py
.venv\Scripts\python.exe step7_power.py
.venv\Scripts\python.exe step8_synthesis.py
```
Each script is self-contained and writes its own CSV/PNG outputs.

### View the notebook
```powershell
.venv\Scripts\jupyter notebook marketing_lab.ipynb
```
The notebook (`marketing_lab.ipynb`, 80 cells) contains all steps with inline outputs and markdown commentary. Kernel: `w7d2-venv`.

---

## File Structure

```
├── marketing_lab.ipynb          # Main notebook (80 cells, Steps 2–8)
├── marketing_data.csv           # Cleaned dataset (200,000 × 21 cols)
├── executive_memo.md            # Executive summary and recommendations
│
├── step3_metrics.py             # Channel descriptives & visualisations
├── step4_ttests.py              # Welch's t-tests
├── step5_fisher.py              # Fisher's Exact Tests
├── step6_corrections.py         # Bonferroni & BH FDR correction
├── step7_power.py               # Power analysis
├── step8_synthesis.py           # Bootstrap CIs, composite score, allocation
│
├── step*_*.csv                  # Per-step result tables
├── step*_*.png                  # Per-step visualisations
└── archive/                     # Raw source data
```

---

## Assumptions & Notes

- **Synthetic data.** The dataset was generated programmatically. All channels were drawn from the same underlying distribution. No real-world marketing conclusions can be drawn — findings reflect random variation, not genuine channel effects.
- **min-max normalisation is misleading on near-identical data.** An initial composite scoring approach was considered but discarded: normalising metrics with a near-zero range (e.g. ROAS spread of 0.019) amplifies noise into apparent signal. The composite scores produced rankings that did not reflect any real difference.
- **Statistical significance ≠ practical significance.** With n ≈ 200,000, even a 0.05 pp conversion difference yields p < 0.001. All significant findings have Odds Ratios ≤ 1.008 — far below any business-relevant threshold.
- **No causal inference.** All tests are observational. Channel assignment is not randomised in the dataset, so differences (however small) cannot be attributed to channel effectiveness.
- **Bootstrap CIs** use 1,000 resamples with `numpy.random.default_rng(seed=42)` for reproducibility.
- **Power simulation** for CPA uses vectorised numpy simulation (`n_sim=10,000`); conversion power uses the normal approximation to the difference in proportions.
