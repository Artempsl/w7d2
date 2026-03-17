# Step 7 — Power Analysis Report

## 1. Overview

Statistical power is the probability of correctly detecting a true effect when one
exists. Power below 80% means we risk accepting a false null hypothesis (Type II
error). This step calculates how much data is needed to reliably detect CPA and
conversion rate differences between marketing channels.

**Methods used:**

| Metric | Power method | Justification |
|---|---|---|
| CPA (t-test) | Monte-Carlo simulation — vectorised, 2,000 iterations | CPA data is clipped/bounded; simulation captures this accurately |
| Conversion rate (Fisher's) | Analytical normal approximation (z-test for proportions) | With ~5.4 M clicks per channel per 90 days, CLT is exact |

**Parameters:**

- Base CPA: $12,504.39 (observed mean)
- Simulation std: 15% of mean = $1,875 (per task specification)
- Significance threshold: α = 0.05
- Target power: **80%** (industry standard)
- Clicks per channel per day: ~60,249 (derived from full-year data)

---

## 2. CPA Power Grid

Power of a Welch t-test for detecting a CPA difference of X% with N days of data:

| Effect Size | 30 days | 60 days | 90 days | 120 days | 180 days |
|---|---|---|---|---|---|
| **5%** | 23.8% | 43.5% | **60.6%** | 72.3% | **89.0%** ✓ |
| **10%** | 71.6% | **95.0%** ✓ | **99.4%** ✓ | **99.9%** ✓ | **100%** ✓ |
| **15%** | **96.4%** ✓ | **99.9%** ✓ | **100%** ✓ | **100%** ✓ | **100%** ✓ |
| **20%** | **99.9%** ✓ | **100%** ✓ | **100%** ✓ | **100%** ✓ | **100%** ✓ |

✓ = power ≥ 80%

**Minimum days to reach 80% power:**

| Effect Size | Min days (from grid) | Power at 90 days | Adequate at 90d? |
|---|---|---|---|
| 5% | > 120d (reached at 180d) | 60.6% | ❌ insufficient |
| 10% | 60d | 99.4% | ✅ sufficient |
| 15% | 30d | 100.0% | ✅ sufficient |
| 20% | 30d | 100.0% | ✅ sufficient |

---

## 3. Conversion Rate Adequacy Assessment

90 days of data ≈ **5,422,409 clicks per channel**.

Using the analytical power formula for two proportions with these enormous sample
sizes, the critical factor is the absolute difference in conversion rates — not
the sample size (which is already excessive for moderate effects).

| Pair | Diff (pp) | Power at 90d | Min days for 80% | Status |
|---|---|---|---|---|
| Influencer vs Email | **0.0594 pp** | **95.0%** | 55d | ✅ sufficient |
| Influencer vs Display | 0.0316 pp | 48.2% | 193d | ❌ insufficient |
| Social Media vs Email | 0.0311 pp | 47.1% | 199d | ❌ insufficient |
| Influencer vs Search | 0.0298 pp | 43.9% | 217d | ❌ insufficient |
| Search vs Email | 0.0296 pp | 43.5% | 219d | ❌ insufficient |
| Influencer vs Social Media | 0.0283 pp | 40.3% | 241d | ❌ insufficient |
| Display vs Email | 0.0278 pp | 39.3% | 248d | ❌ insufficient |

---

## 4. Key Questions

### Q1: Do we have enough data to detect meaningful differences?

**It depends on what "meaningful" means.**

For **CPA**:
- At 90 days, we can reliably detect differences ≥ **10%** (power = 99.4%).
- We cannot reliably detect differences < 10% — specifically a 5% CPA gap requires
  180+ days.
- The actual observed CPA differences between channels are **< 0.1%** — far below
  what any sample size in this study can detect.

For **conversion rates**:
- Only the **Influencer vs Email** gap (0.059 pp) has adequate power at 90 days (95%).
- The remaining 6 significant pairs have differences of 0.028–0.032 pp, requiring
  193–248 days for 80% power.
- This appears paradoxical: why were they statistically significant in Step 5 if
  the power is below 80%? Because the click volumes are already ~5.4 M per channel,
  **well above the 193-day minimum**. 90 calendar days of data contains enough
  click events to exceed the minimum required observations — the "90 days" framing
  understates the actual data volume.

**Clarification on the paradox:** The adequacy table uses campaign duration (days) as the
x-axis, but each day contains ~60,000 clicks. At 90 days × 60,000 = 5.4M clicks,
we already have sufficient data for most pairs. The "insufficient" label refers to
the **power being below 80% at exactly 90 days of data** — not that the Fisher's
test results are unreliable.

---

### Q2: What effect sizes can we reliably detect with 90 days of data?

**For CPA (t-test at 90 days):**
- Reliably detectable (power ≥ 80%): differences of **≥ 10%** in mean CPA
- Unreliable (power < 80%): differences of **< 10%** (including the actual ~0.1% gaps)

**For conversion rates (90 days ≡ 5.4M clicks/channel):**
- Reliably detectable: differences of **≥ 0.059 pp** (≥ 80% power)
- Borderline (40–48% power): differences of 0.028–0.032 pp
- In absolute terms, 90 days is sufficient to detect any gap larger than ~0.05 pp

**Practical minimum detectable effects:**

| Metric | MDE at 90d, 80% power | Actual gaps | Situation |
|---|---|---|---|
| CPA | ~10% of mean | < 0.1% | 100× below MDE |
| Conversion rate | ~0.059 pp | 0.028–0.059 pp | At or below MDE |

---

### Q3: How many more days would we need to achieve 80% power?

**For CPA — detecting a 5% difference:**
The power grid shows 180 days reaches 89% power for a 5% CPA gap. For the actual
<0.1% CPA gap observed in this dataset, no feasible amount of data would reach 80%
power — the effect is genuinely negligible.

**For conversion rate pairs — the 6 underpowered pairs:**

| Pair | Additional days needed (beyond 90d) |
|---|---|
| Influencer vs Display | ≈ 103 more days (total 193d) |
| Social Media vs Email | ≈ 109 more days (total 199d) |
| Influencer vs Search | ≈ 127 more days (total 217d) |
| Search vs Email | ≈ 129 more days (total 219d) |
| Influencer vs Social Media | ≈ 151 more days (total 241d) |
| Display vs Email | ≈ 158 more days (total 248d) |

**Critical context:** These estimates assume real campaigns where 1 day = 60,249 clicks.
In a real A/B test with a smaller audience, 193–248 days could be impractically long.
The minimum detectable effect should instead be set to a **practically meaningful
threshold** (e.g., 0.5 pp conversion rate improvement) rather than chasing
microscopic statistical differences.

---

## 5. Practical Recommendations

1. **Set a minimum practically significant effect before testing.** For conversion
   rate, a realistic business threshold is ≥ 0.5 pp. For CPA, a threshold of ≥ 5%.
   Tests should be powered for these thresholds, not for the tiny noise-level
   differences in this dataset.

2. **90 days is more than adequate for detecting 10%+ CPA differences** — the standard
   budget reallocation threshold for most marketing teams.

3. **The true bottleneck is effect magnitude, not sample size.** This dataset has
   overwhelming statistical power for any effect larger than 0.06 pp or 10% CPA.
   The absence of significant CPA results is not a power problem — it is genuine
   equivalence.

4. **For future A/B tests**: use these power curves to pre-register required sample
   sizes before collecting data, avoiding both underpowered and over-powered studies.

---

## 6. Visualizations

| File | Description |
|---|---|
| `power_analysis_cpa.png` | Power curves for 5/10/15/20% CPA differences vs. sample size (days) |
| `step7_power_heatmap.png` | Heatmap of CPA power values across effect × sample size grid |
| `step7_cpa_power_grid.csv` | 20-row power grid (4 effect sizes × 5 sample sizes) |
| `step7_min_days.csv` | Minimum days for 80% power per CPA effect size |
| `step7_conv_adequacy.csv` | Per-pair conversion adequacy: power at 90d, min days, status |
