# Executive Memo: Marketing Channel ROI Comparison

| Field      | Detail                              |
|------------|-------------------------------------|
| **Title**  | Marketing Channel Performance Analysis – Full Statistical Review |
| **Date**   | March 17, 2026                      |
| **Analyst** | Data Science Team                  |
| **Dataset** | `marketing_campaign_dataset.csv` — 200,000 synthetic campaign records |
| **Channels** | Display, Email, Influencer, Search, Social Media (~40,000 records each) |
| **Analysis Period** | Full dataset (one cross-sectional snapshot)            |

---

## Executive Summary

A comprehensive statistical analysis of five marketing channels across five performance metrics reveals that **no channel demonstrates practically meaningful superiority** in any measured dimension. While conversion rate differences between certain pairs are statistically significant after rigorous multiple-comparisons correction, the **maximum absolute difference is 0.059 percentage points** (OR = 1.008) — a magnitude with no actionable business impact. CPA differences are non-significant across all 10 pairs (Cohen's d < 0.014).

**The data do not provide sufficient evidence to justify an unequal budget allocation.** When no channel is demonstrably better, favouring one over another is an arbitrary decision, not a data-driven one. The default position — **equal distribution of 20% per channel** — is the most defensible recommendation given the available evidence. Any reallocation must await real-world data and randomised channel experiments. All findings carry the critical caveat that the dataset is **synthetic** and observed patterns are artefacts of the random data-generating process.

---

## Key Findings

### 1. Channel Performance Overview

| Channel       | CPA (mean) | Conv. Rate | ROAS  | CTR    | Engagement |
|--------------|:----------:|:----------:|:-----:|:------:|:----------:|
| Display       | $12,508    | 8.006%     | 5.007 | 14.13% | 5.506      |
| Email         | $12,495    | 7.978%     | 4.994 | 13.95% | 5.500      |
| Influencer    | $12,507    | 8.037%     | 5.011 | 14.03% | 5.483      |
| Search        | $12,499    | 8.008%     | 5.008 | 13.99% | 5.487      |
| Social Media  | $12,513    | 8.009%     | 4.992 | 14.10% | 5.498      |

> **Key observation:** Absolute spreads across all channels are negligible — CPA range: $18 (0.1%); ROAS range: 0.019 (0.4%); conversion range: 0.059 pp (0.7%). No channel consistently outperforms the others. A composite ranking constructed from these values would reflect measurement noise, not genuine performance differences.

### 2. Statistically Significant Differences

**CPA (t-tests, Step 4):** 0 out of 10 channel pairs showed significant CPA differences (all p > 0.05, all Cohen's d < 0.014 — negligible effect). Bootstrap 95% CIs confirm: all CPA confidence intervals overlap completely, with CI widths under $1.

**Conversion Rate (Fisher's Exact, Step 5):** 7 out of 10 pairs reached statistical significance (p < 0.05) before correction.

**After multiple comparisons correction (Step 6):**
- Bonferroni threshold (α = 0.0005): 7/10 pairs significant
- Benjamini-Hochberg FDR: 7/10 pairs significant
- **Maximum Odds Ratio: 1.008** (Influencer vs Email)
- **Maximum absolute difference: 0.059 pp** (Influencer: 8.037% vs Email: 7.978%)

FDR-confirmed significant pairs (all remain below OR 1.009):

| Pair                       | Rate A   | Rate B   | OR    | p (FDR-corrected) |
|---------------------------|:--------:|:--------:|:-----:|:-----------------:|
| Influencer vs Social Media | 8.037%   | 8.009%   | 1.004 | 0.0009            |
| Influencer vs Search       | 8.037%   | 8.008%   | 1.004 | 0.0006            |
| Influencer vs Display      | 8.037%   | 8.006%   | 1.004 | 0.0005            |
| Influencer vs Email        | 8.037%   | 7.978%   | 1.008 | < 0.0001          |
| Social Media vs Email      | 8.009%   | 7.978%   | 1.004 | 0.0005            |
| Search vs Email            | 8.008%   | 7.978%   | 1.004 | 0.0006            |
| Display vs Email           | 8.006%   | 7.978%   | 1.004 | 0.0009            |

Statistical significance at this scale (n ≈ 200,000) can detect differences with no business relevance.

### 3. Data Adequacy (Power Analysis, Step 7)

| Scenario                              | Study Duration | Power   | Assessment   |
|--------------------------------------|:--------------:|:-------:|:------------:|
| CPA – 5% relative effect             | 90 days        | 60.6%   | Insufficient |
| CPA – 10% relative effect            | 90 days        | 99.4%   | Sufficient   |
| CPA – 15%/20% relative effect        | 90 days        | 100%    | Sufficient   |
| Conv: Influencer vs Email (0.059 pp) | 90 days        | 95.0%   | Sufficient   |
| Conv: other 6 pairs (0.028–0.032 pp) | 90 days        | 39–48%  | Insufficient |

**Key implication:** The study is sufficiently powered to detect conversion rate differences as small as ~0.06 pp (Influencer vs Email). For the remaining six pairs with differences of ~0.03 pp, 193–248 days of data would be needed to achieve 80% power. Given the negligible practical magnitude of these differences, the cost of collecting additional data outweighs the informational value.

For CPA comparisons, the study is powered for effects ≥ 10% (a $1,250 absolute difference). No such difference exists in this dataset.

---

## Recommendations

### 1. Resource Allocation

**Recommended allocation: equal distribution — 20% per channel.**

| Channel       | Recommended Share | $10M Budget |
|--------------|:-----------------:|:-----------:|
| Display       | 20.0%             | $2,000,000  |
| Email         | 20.0%             | $2,000,000  |
| Influencer    | 20.0%             | $2,000,000  |
| Search        | 20.0%             | $2,000,000  |
| Social Media  | 20.0%             | $2,000,000  |

**Rationale:** Statistical analysis found no practically meaningful performance difference between any pair of channels. Allocating unequal budgets based on negligible differences (e.g. $18 CPA gap, 0.059 pp conversion gap) would create an appearance of data-driven decision-making without the substance. Equal allocation is the correct default when evidence is absent.

> **Important:** This recommendation applies only in the absence of evidence. As soon as real-world data reveals a channel-specific effect exceeding a pre-defined minimum detectable effect (e.g. ≥10% CPA improvement), budget should be rebalanced accordingly.

### 2. Strategic Actions

1. **Maintain equal-split budget until real-world evidence emerges.** No channel is demonstrably superior. Deviating from equal allocation requires an evidence threshold, not a heuristic.

2. **Run randomised channel experiments (incrementality tests).** Assign holdout groups per channel to measure true causal lift. Observational data, even at 200,000 records, cannot establish causality.

3. **Define minimum detectable effect (MDE) before any experiment.** For CPA, a 10% difference (~$1,250) is detectable in 90 days. For conversion rate, differences below 0.06 pp require 200+ days — set the MDE at a level that is business-relevant, not just statistically detectable.

4. **Prioritise quality metrics over quantity.** With 200,000 records, even a 0.03 pp difference can be statistically significant but operationally meaningless. Align statistical thresholds with minimum business-relevant effect sizes.

5. **Collect longitudinal data for time-series decomposition.** The current cross-sectional dataset precludes trend, seasonality, and attribution analysis. Time-stamped impressions and click-through data would unlock richer insights.

---

## Statistical Caveats

| Caveat | Detail |
|--------|--------|
| **Synthetic dataset** | All data were generated programmatically. Observed patterns reflect the random seed, not market reality. No genuine business conclusions can be drawn. |
| **Multiple comparisons** | 20 tests across CPA (10) and conversion (10). Bonferroni correction was applied (α/20 = 0.0025) and Benjamini-Hochberg FDR at q = 0.05. Both methods confirmed the same 7 significant pairs in conversion. |
| **Confidence intervals** | Bootstrap 95% CIs for CPA are < $1 wide (40,000 obs per channel). This precision is an artefact of the sample size rather than evidence of clustering. |
| **Statistical vs practical significance** | Large N makes trivial effects highly significant. Odds Ratios ≤ 1.008 and Cohen's d < 0.014 are well below any business-relevant threshold. |
| **Power analysis limitations** | Power estimates for conversion pairs use a normal approximation to the proportion difference; exact Fisher power would differ marginally at small differences. |
| **No causal inference** | Observational data. Channel assignment is not randomised; confounding variables (audience, seasonality, creative quality) may explain observed differences in real datasets. |
| **t-test assumptions** | Two-sample Welch's t-tests assume approximately normal means (satisfied by CLT at n ≈ 40,000) and independence, which holds given the dataset structure. |

---

## Next Steps

1. **Obtain real campaign data** — replace synthetic data with actual CRM/ad-platform records.
2. **Implement an incrementality testing framework** — randomised holdout groups per channel.
3. **Build a live dashboard** — track CPA, ROAS, and conversion rate in near-real-time with automated alerting at pre-specified MDE thresholds.
4. **Conduct audience-segment analysis** — disaggregate by demographics, geography, and device type to reveal heterogeneous treatment effects.
5. **Attribution modelling** — apply Shapley-value or Markov-chain attribution to multi-touch customer journeys instead of last-click.

---

*Prepared by Data Science Team | Marketing Channel ROI Lab | March 17, 2026*
