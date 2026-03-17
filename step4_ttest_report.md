# Step 4 — Statistical Comparisons Report: Pairwise t-Tests

## 1. Overview

This report documents all pairwise independent-samples t-tests comparing marketing
channel performance across five business-critical metrics. Welch's t-test
(unequal variances assumed) was applied to every pair of the five channels, yielding
**50 total comparisons (5 metrics × C(5,2) = 10 pairs)**.

---

## 2. Metric Selection & Rationale

| Metric | Column | Business Rationale |
|---|---|---|
| **CPA** | `CPA` | Cost per acquisition — primary cost-efficiency indicator |
| **ROAS** | `ROAS` | Revenue per dollar spent — revenue return measure |
| **Conversion Rate** | `Conversion_Rate` | Fraction of clicks converting — campaign effectiveness |
| **CTR** | `CTR` | Click-through rate — ad relevance / audience engagement |
| **Engagement Score** | `Engagement_Score` | Platform engagement quality (likes, shares, time-on-site) |

These five cover the full funnel: impression quality (CTR) → engagement quality
(Engagement_Score) → conversion efficiency (Conversion_Rate) → cost and revenue
outcomes (CPA, ROAS).

---

## 3. Methodology

- **Test**: Welch's independent two-sample t-test (`scipy.stats.ttest_ind`, `equal_var=False`)
  — robust to unequal group variances and unequal sample sizes
- **Significance threshold**: α = 0.05
- **Effect size**: Cohen's d, computed with pooled SD from both groups  
  `d = (mean_A − mean_B) / sqrt((var_A + var_B) / 2)`
- **Interpretation thresholds**:

  | |d| range | Label |
  |---|---|
  | < 0.2 | negligible |
  | 0.2 – 0.5 | small |
  | 0.5 – 0.8 | medium |
  | ≥ 0.8 | large |

- **Sample sizes**: ≈ 40,000 per channel (each comparison uses ~80,000 observations)
- **Channels**: Display, Email, Influencer, Search, Social Media

---

## 4. Results Summary

| Metric | Pairs tested | Significant (p < 0.05) | All effect sizes |
|---|---|---|---|
| CPA | 10 | **0** | negligible |
| ROAS | 10 | **0** | negligible |
| Conversion Rate | 10 | **0** | negligible |
| CTR | 10 | **0** | negligible |
| Engagement Score | 10 | **0** | negligible |
| **Total** | **50** | **0 (0%)** | — |

---

## 5. Top 10 Comparisons (Smallest p-values)

The following 10 comparisons came closest to reaching significance, yet all remain
comfortably above α = 0.05:

| Metric | Channel A | Channel B | Mean A | Mean B | % Diff | p-value | Cohen's d |
|---|---|---|---|---|---|---|---|
| CTR | Display | Email | 0.14127 | 0.13949 | −1.26% | **0.0549** | −0.0136 |
| Conversion Rate | Email | Influencer | 0.07979 | 0.08032 | +0.66% | **0.0665** | +0.0130 |
| CTR | Email | Social Media | 0.13949 | 0.14104 | +1.11% | 0.0935 | +0.0119 |
| ROAS | Influencer | Social Media | 5.0111 | 4.9918 | −0.38% | 0.1160 | −0.0111 |
| CTR | Display | Search | 0.14127 | 0.13994 | −0.94% | 0.1514 | −0.0101 |
| ROAS | Email | Influencer | 4.9943 | 5.0111 | +0.34% | 0.1713 | +0.0097 |
| ROAS | Search | Social Media | 5.0084 | 4.9918 | −0.33% | 0.1772 | −0.0095 |
| ROAS | Display | Social Media | 5.0066 | 4.9918 | −0.30% | 0.2285 | −0.0085 |
| Conversion Rate | Email | Social Media | 0.07979 | 0.08014 | +0.43% | 0.2286 | +0.0085 |
| CTR | Search | Social Media | 0.13994 | 0.14104 | +0.79% | 0.2331 | +0.0084 |

---

## 6. Key Findings

### 6.1 No Statistically Significant Differences

Zero out of 50 comparisons reached the p < 0.05 threshold. Even with samples of
~40,000 per group (statistical power > 0.99 for any effect size ≥ 0.2), no metric
shows a detectable difference between any pair of channels.

### 6.2 All Effect Sizes Are Negligible

The largest absolute Cohen's d observed is **|d| = 0.0136** (CTR, Display vs Email).
This is 14× smaller than the conventional lower bound for a "small" effect (d = 0.2).
All 50 values fall within a narrow range of ±0.014.

### 6.3 Maximum Percentage Differences Are Trivially Small

The largest raw difference across all comparisons is **~1.3%** (CTR). For CPA and ROAS
— the two most budget-sensitive metrics — all pairwise differences are below **0.4%**.
These margins are economically indistinguishable in any real budget-allocation scenario.

### 6.4 Consistent Pattern Across All Metrics

The absence of significance is uniform: it does not disappear for a specific metric
or a specific channel pair. This uniformity is characteristic of a synthetic dataset
where performance parameters were drawn from the same underlying distribution for all
channels.

---

## 7. Business Interpretation

Because no channel outperforms another on CPA, ROAS, Conversion Rate, CTR, or
Engagement Score, the data provide **no statistical basis for differential budget
allocation**. Under these results:

- Shifting spend from any channel to another is statistically equivalent.
- Any observed performance difference in an aggregate report reflects sampling noise,
  not a genuine channel effect.
- The decision cannot be supported by a "best channel" conclusion from this dataset.

**Practical recommendation**: In a real-world context with these results, the analyst
should (a) collect more granular data (by campaign, audience segment, season) and
(b) apply a multiple-comparison correction to ensure family-wise significance is
not inflated.

---

## 8. Visualizations

| File | Description |
|---|---|
| `metric_comparison_heatmap.png` | 5 heatmaps of pairwise p-values per metric (green = borderline, red = far from significance) |
| `effect_size_heatmap.png` | 5 heatmaps of Cohen's d per metric (diverging color, center = 0) |
| `step4_significance_summary.png` | Bar chart — count of significant pairs per metric (all zero) |
| `step4_ttest_results.csv` | Full 50-row results table with t-stat, p-value, Cohen's d, effect label, significance flag |

---

## 9. Limitations & Next Steps

1. **Multiple comparisons problem**: 50 simultaneous tests inflate the family-wise
   error rate. Even at α = 0.05 one would expect ~2.5 false positives by chance.
   Step 5 applies Bonferroni and Benjamini-Hochberg corrections.

2. **Synthetic data caveat**: The uniformity of results is a direct consequence of
   the dataset's synthetic construction. Real-world marketing data would typically
   show channel performance gaps of 10–30% on CPA/ROAS.

3. **Temporal effects ignored**: These tests pool all time periods. A channel that
   is dramatically better in Q4 would appear average. Time-stratified tests are
   warranted in a real analysis.
