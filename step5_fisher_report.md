# Step 5 — Fisher's Exact Test Report: Binary Conversion Outcomes

## 1. Overview

This report documents the application of **Fisher's exact test** to compare binary
conversion outcomes across five marketing channels. Unlike the t-test on continuous
rates (Step 4), Fisher's exact test works directly on integer counts, exploiting the
full statistical power of ~22 million aggregated click events per channel.

---

## 2. Binary Outcome Definition

| Concept | Source | Value |
|---|---|---|
| Total attempts | `Clicks` column | Impressions that received a click |
| Successes (conversions) | `round(Clicks × Conversion_Rate)` | Integer conversion count |
| Failures (non-conversions) | `Clicks − Conversions` | Click-throughs that did not convert |

Each channel's data is aggregated into a single row before testing.

---

## 3. Aggregated Channel Summary

| Channel | Conversions | Total Clicks | Non-Conversions | Conversion Rate |
|---|---|---|---|---|
| Influencer | 1,771,265 | 22,037,657 | 20,266,392 | **8.0374%** |
| Social Media | 1,758,455 | 21,955,724 | 20,197,269 | 8.0091% |
| Search | 1,764,235 | 22,032,144 | 20,267,909 | 8.0076% |
| Display | 1,763,763 | 22,030,979 | 20,267,216 | 8.0058% |
| Email | 1,747,009 | 21,897,902 | 20,150,893 | **7.9780%** |

Overall average conversion rate: **8.008%**

---

## 4. Methodology

- **Test**: `scipy.stats.fisher_exact(table, alternative='two-sided')`
- **Contingency table per pair**:
  ```
  [[conversions_A,     non_conversions_A],
   [conversions_B,     non_conversions_B]]
  ```
- **Significance threshold**: α = 0.05
- **Effect measure**: Odds ratio (OR = 1 means no effect; OR > 1 means Channel A converts better)
- **Total comparisons**: C(5,2) = **10 pairs**

---

## 5. Full Results Table

| Channel A | Channel B | Rate A | Rate B | % Diff | Odds Ratio | p-value | Significant |
|---|---|---|---|---|---|---|---|
| Influencer | Email | 8.0374% | 7.9780% | +0.745% | 1.008106 | **< 0.000001** | ✅ |
| Influencer | Display | 8.0374% | 8.0058% | +0.395% | 1.004294 | **0.000112** | ✅ |
| Social Media | Email | 8.0091% | 7.9780% | +0.390% | 1.004241 | **0.000145** | ✅ |
| Influencer | Search | 8.0374% | 8.0076% | +0.373% | 1.004060 | **0.000259** | ✅ |
| Search | Email | 8.0076% | 7.9780% | +0.371% | 1.004030 | **0.000301** | ✅ |
| Influencer | Social Media | 8.0374% | 8.0091% | +0.354% | 1.003849 | **0.000538** | ✅ |
| Display | Email | 8.0058% | 7.9780% | +0.349% | 1.003796 | **0.000664** | ✅ |
| Social Media | Display | 8.0091% | 8.0058% | +0.041% | 1.000443 | 0.690 | ❌ |
| Search | Display | 8.0076% | 8.0058% | +0.022% | 1.000233 | 0.834 | ❌ |
| Social Media | Search | 8.0091% | 8.0076% | +0.019% | 1.000210 | 0.851 | ❌ |

---

## 6. Key Questions

### Q1: Which channels have significantly different conversion rates?

**7 out of 10 pairs are statistically significant (p < 0.05).**

The significant structure follows a clear pattern:

- **Influencer** is significantly higher than all other four channels
- **Email** is significantly lower than all other four channels
- **Social Media, Search, and Display** are statistically indistinguishable from each
  other (all three mutual comparisons: p > 0.69)

This creates two natural tiers:

| Tier | Channels | Avg. Conv. Rate |
|---|---|---|
| High (isolated) | Influencer | 8.037% |
| Mid (cluster) | Social Media, Search, Display | ~8.007% |
| Low (isolated) | Email | 7.978% |

---

### Q2: Are the differences practically significant (large enough to matter)?

**No — all differences are economically negligible despite statistical significance.**

| Metric | Value |
|---|---|
| Maximum absolute difference | +0.0595 percentage points (Influencer vs Email) |
| Maximum relative difference | +0.745% (Influencer vs Email) |
| Largest odds ratio | 1.008 (Influencer vs Email) |
| All other odds ratios | between 1.000210 and 1.004294 |

An odds ratio of 1.008 means that for every 1,000 clicks in Email, Influencer produces
approximately 8 additional conversions. Given the budgets, operational costs, and
creative differences between channels, a 0.06 pp gap is not a meaningful basis for
reallocation.

**Why is Fisher's significant but t-tests were not (Step 4)?**  
With ~22 million observations pooled per channel, Fisher's exact test achieves
near-infinite statistical power. It detects a true difference of 0.06 pp — real, but
irrelevant. This is a textbook case of the distinction between *statistical significance*
and *practical significance*.

---

### Q3: How do Fisher's exact test results compare to t-test results on conversion rates?

| Aspect | Step 4 t-tests | Step 5 Fisher's exact |
|---|---|---|
| Test level | Row-level (~1 observation each) | Aggregated counts (~22 M per channel) |
| Total tests | 50 (5 metrics × 10 pairs) | 10 (conversion only) |
| Significant | **0 / 50 (0%)** | **7 / 10 (70%)** |
| Maximum effect | Cohen's d = 0.013 (negligible) | Odds ratio = 1.008 (negligible) |
| Conclusion | No detectable differences | Statistically real but practically trivial |

**Key insight**: The reversal in significance is entirely explained by statistical power.

- **t-test** uses each row's `Conversion_Rate` (one decimal number per campaign, ~2,000 unique values per channel). The within-channel variance dominates the between-channel signal.
- **Fisher's exact** pools all 22 million binary events per channel. The law of large numbers reduces sampling noise to near-zero, making even a 0.06 pp true difference detectable.

**Both tests agree on the substantive conclusion**: conversion rates across channels
differ by less than 1% and do not justify differential investment decisions based on
this metric alone.

---

## 7. Visualizations

| File | Description |
|---|---|
| `rate_comparison.png` | Horizontal bar chart of conversion rates per channel, sorted by total clicks, with overall average reference line |
| `step5_pvalue_plot.png` | Forest-style −log₁₀(p-value) chart per pair, color-coded by significance |
| `step5_fisher_results.csv` | Full 10-row results table with counts, rates, OR, p-value, significance flag |

---

## 8. Limitations

1. **Synthetic data**: The ~0.06 pp difference between Influencer and Email is an
   artifact of random number generation, not a meaningful channel effect. In real
   datasets, conversion rate gaps of 2–10 pp would be common.

2. **Aggregation assumption**: Fisher's exact assumes all observations within a
   channel are independent. In reality, repeated visitors, campaign batches, and
   seasonal effects introduce correlation, violating this assumption.

3. **No multiple-comparison correction applied here**: 10 simultaneous Fisher's tests
   raise the family-wise error rate. Applying Bonferroni threshold (α/10 = 0.005)
   would retain 6/7 significant results (Influencer vs Email remains significant at
   p < 1e-6; the borderline cases do not change the practical conclusion).
