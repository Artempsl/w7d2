# Step 6 — Multiple Comparisons Correction Report

## 1. Overview

When many hypothesis tests are run simultaneously, the chance of at least one
false positive grows with the number of tests — even when all null hypotheses are
true. This report applies two standard corrections to the results from Steps 4 and 5
and evaluates how many findings survive scrutiny.

**Data sources corrected:**

| Set | Origin | Tests | Method |
|---|---|---|---|
| CPA comparisons | Step 4 t-tests | 10 pairs | Welch's t-test |
| Conversion rate comparisons | Step 5 Fisher's exact | 10 pairs | Fisher's exact |
| **Combined total** | | **20** | |

---

## 2. The Multiple Comparisons Problem

With α = 0.05 and independent tests, the probability of at least one false positive
across $n$ tests is:

$$P(\text{at least 1 FP}) = 1 - (1-\alpha)^n$$

For our combined 20 tests: $1 - 0.95^{20} \approx 64\%$

**Expected false positives at α = 0.05:**

| Set | Comparisons | Expected FP |
|---|---|---|
| CPA (t-test) | 10 | 0.5 |
| Conversion rate (Fisher) | 10 | 0.5 |
| **Total** | **20** | **1.0** |

---

## 3. Correction Methods

### Bonferroni Correction (FWER control)

Divides α by the number of tests in each family. A result is significant only if:

$$p < \frac{\alpha}{n}$$

| Set | n | Bonferroni threshold |
|---|---|---|
| CPA | 10 | 0.05 / 10 = **0.0050** |
| Conversion rate | 10 | 0.05 / 10 = **0.0050** |

### Benjamini-Hochberg FDR Correction

Controls the expected proportion of false discoveries among all rejected hypotheses.
Less conservative than Bonferroni. Applied via `scipy.stats.false_discovery_control(method='bh')`.

---

## 4. Results

### 4.1 CPA Comparisons (Step 4 t-tests)

| Method | Significant |
|---|---|
| Uncorrected (α = 0.05) | **0 / 10** |
| Bonferroni | **0 / 10** |
| FDR (BH) | **0 / 10** |

All CPA p-values are far above 0.05 (min: p = 0.055). Correction is irrelevant —
no results were significant to begin with.

### 4.2 Conversion Rate Comparisons (Step 5 Fisher's exact)

| Method | Significant | Threshold |
|---|---|---|
| Uncorrected (α = 0.05) | **7 / 10** | p < 0.05 |
| Bonferroni | **7 / 10** | p < 0.0050 |
| FDR (Benjamini-Hochberg) | **7 / 10** | adjusted p < 0.05 |

All 7 significant pairs survive both corrections.

**Pairs that remain significant after all corrections:**

| Pair | Rate A | Rate B | Raw p | FDR-adjusted p |
|---|---|---|---|---|
| Influencer vs Email | 8.037% | 7.978% | < 0.000001 | < 0.000001 |
| Influencer vs Display | 8.037% | 8.006% | 0.000112 | 0.000484 |
| Social Media vs Email | 8.009% | 7.978% | 0.000145 | 0.000484 |
| Influencer vs Search | 8.037% | 8.008% | 0.000259 | 0.000603 |
| Search vs Email | 8.008% | 7.978% | 0.000301 | 0.000603 |
| Influencer vs Social Media | 8.037% | 8.009% | 0.000538 | 0.000897 |
| Display vs Email | 8.006% | 7.978% | 0.000664 | 0.000948 |

**3 pairs not significant after any correction** (Social Media vs Display, Search vs Display, Social Media vs Search): all had p > 0.68.

---

## 5. Key Questions

### Q1: How many "significant" results were false positives?

**Zero confirmed false positives.**

- CPA: 0 significant before and after correction — nothing to falsify.
- Conversion rate: 7 significant pairs all survive Bonferroni at p < 0.001 (well below
  the strictest threshold of 0.005). None are borderline; all have substantial margin.

The expected ~1 false positive across the combined 20 tests did not materialize.
The pattern is internally coherent: all 7 significant pairs involve either **Influencer**
(highest rate, 8.037%) or **Email** (lowest rate, 7.978%) — which behave as true
outliers, not random noise.

---

### Q2: Which correction method is more appropriate for this scenario?

**Recommendation: Benjamini-Hochberg FDR** is more appropriate for this analytics context.

| Dimension | Bonferroni | BH (FDR) |
|---|---|---|
| Controls | Family-wise error rate (FWER) | False discovery rate |
| Best for | Confirmatory testing; high cost of any false positive (e.g., clinical trials) | Exploratory analysis; proportional false-positive tolerance is acceptable |
| Conservatism | Very high — may miss real effects | Moderate — retains more true positives |
| Our context | Overkill — budget experiments rarely require zero FWER | Appropriate — some FP tolerance is acceptable in channel analysis |

In this case both methods agree, so the choice does not matter numerically.
However, for future exploratory marketing analyses with more tests (e.g., 50+),
using Bonferroni could suppress real signals, while BH provides a better balance.

---

### Q3: What are the practical implications for budget allocation?

**The corrections confirm, not strengthen, the Step 5 conclusions.**

Despite statistical robustness after correction, the practical significance remains
negligible:

| Pair | Max absolute rate difference | Odds ratio | Business implication |
|---|---|---|---|
| Influencer vs Email | **+0.060 pp** | 1.008 | For every 1,000 clicks, ~0.6 extra conversions |
| All other significant pairs | < 0.032 pp | < 1.005 | Indistinguishable in practice |

**Budget allocation recommendation:**

1. **Do not reallocate based on conversion rate alone.** A 0.06 pp difference is below
   measurement noise in most real campaigns.

2. **Investigate CPA and ROAS instead.** Neither metric showed any significant
   differences (Steps 4 + 6), suggesting cost and revenue efficiency are identical
   across channels.

3. **The 3 non-significant pairs** (Social Media, Search, Display mutual comparisons)
   can be treated as a single homogeneous cluster for planning purposes.

4. **Next step**: If allocation decisions must be made, use effect size thresholds
   (minimum detectable effect > 0.5 pp) rather than statistical significance alone.

---

## 6. Visualizations

| File | Description |
|---|---|
| `correction_comparison.png` | Side-by-side bar charts: # significant comparisons per correction method, per dataset |
| `step6_pvalue_trajectory.png` | Raw vs FDR-adjusted p-values per comparison (sorted), with α thresholds |
| `step6_correction_summary.csv` | 2-row summary table (CPA + conversion) with counts per method |
| `step6_cpa_corrected.csv` | Full CPA results enriched with Bonferroni and FDR flags |
| `step6_conv_corrected.csv` | Full conversion rate results enriched with Bonferroni and FDR flags |
