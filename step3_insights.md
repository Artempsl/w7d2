# Step 3: Key Marketing Insights

**Analysis date:** 2026-03-17  
**Dataset:** Marketing Campaign Performance Dataset (200,000 campaigns, 2021-01-01 – 2021-12-31)  
**Grouping variable:** `Campaign_Type` — 5 channels: Display, Email, Influencer, Search, Social Media

---

## Aggregate Metrics by Channel

| Channel | Campaigns | Impressions | Clicks | Conversions | Total Cost ($) | Total Revenue ($) | CTR | Conv. Rate | CPA ($) | ROAS | Profit ($) | Profit Margin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Display | 39,987 | 220,074,756 | 22,030,979 | 1,763,753 | 22.01B | 110.34B | 0.1001 | 0.0801 | 12,480.68 | 5.0124 | 88.32B | 80.05% |
| Email | 39,870 | 220,144,927 | 21,897,902 | 1,746,961 | 21.86B | 109.27B | 0.0995 | 0.0798 | 12,511.11 | 4.9993 | 87.41B | 80.00% |
| Influencer | 40,169 | 220,769,081 | 22,037,657 | 1,771,218 | 22.13B | 110.94B | 0.0998 | 0.0804 | 12,495.49 | 5.0124 | 88.80B | 80.05% |
| Search | 40,157 | 221,415,139 | 22,032,144 | 1,764,204 | 22.08B | 110.59B | 0.0995 | 0.0801 | 12,518.23 | 5.0073 | 88.50B | 80.03% |
| Social Media | 39,817 | 219,056,401 | 21,955,724 | 1,758,444 | 22.00B | 109.70B | 0.1002 | 0.0801 | 12,512.44 | 4.9857 | 87.69B | 79.94% |

---

## Q1: Which Groups Perform Best on Each Metric?

### CPA (lower is better)
**Winner: Display** — CPA of **$12,480.68**, roughly $37 lower than the worst channel (Search at $12,518.23).  
However, the absolute difference across all channels is only **~$37 (0.3%)** — economically negligible at this scale.

### ROAS (higher is better)
**Winners: Display and Influencer (tied)** — both at **5.0124**.  
Social Media is the weakest at **4.9857**, a gap of only **0.027** — a 0.5% difference.

### Conversion Rate (higher is better)
**Winner: Influencer** — **8.04%** conversion rate, compared to Email's **7.98%** (worst).  
Difference: **0.06 percentage points** — statistically potentially significant given 40K samples but practically negligible.

### CTR (higher is better)
**Winner: Social Media** — CTR of **10.02%**, compared to Email's and Search's **9.95%**.  
Difference: **0.07 percentage points** — marginal.

### Total Profit (higher is better)
**Winner: Influencer** — highest absolute profit at **$88.80B**, driven by the highest campaign count and conversion rate.

### Profit Margin (higher is better)
**Winners: Display and Influencer (tied)** — both at **80.05%** profit margin.  
Range across all channels: **79.94% – 80.05%** — essentially identical.

> **Summary:** No single channel dominates clearly. All five channels are within 1–2% of each other on every metric, suggesting the dataset may represent a balanced/synthetic scenario or that channel differences are genuinely small.

---

## Q2: Which Groups Show the Most Variability in Performance?

### Per-campaign CPA standard deviation

| Channel | Std Dev CPA ($) | Interpretation |
|---|---|---|
| Search | $4,362.90 | **Most variable** — highest spread in cost efficiency |
| Display | $4,341.33 | |
| Email | $4,340.01 | |
| Social Media | $4,323.90 | |
| Influencer | $4,320.16 | **Least variable** — most consistent CPA |

### Per-campaign ROAS standard deviation

| Channel | Std Dev ROAS | Interpretation |
|---|---|---|
| Search | 1.7398 | **Most variable** |
| Influencer | 1.7358 | |
| Social Media | 1.7338 | |
| Email | 1.7328 | |
| Display | 1.7301 | **Least variable** |

> **Key finding:** Variability differences between channels are very small (~1%). **Search** consistently shows the highest spread in both CPA and ROAS — meaning individual Search campaigns have more unpredictable outcomes. **Influencer** and **Display** are the most consistent performers.

> For budget allocation, consistency (low variability) is often as important as mean performance — a predictable channel is lower risk.

---

## Q3: Are There Any Obvious Outliers?

### High-CTR outliers (CTR > 0.50)

| Channel | Outlier campaigns | % of channel |
|---|---|---|
| Social Media | 1,253 | 3.14% |
| Display | 1,243 | 3.11% |
| Influencer | 1,236 | 3.08% |
| Search | 1,231 | 3.07% |
| Email | 1,203 | 3.02% |

- Approximately **3.1% of all campaigns** have CTR > 50%, which is unusually high for any real advertising channel (typical display CTR is < 1%).  
- This pattern is **uniform across all channels** (each has ~1,200–1,250 outliers), suggesting it is a structural feature of the dataset rather than channel-specific behaviour — possibly synthetic data generation artifact, or represents viral/special campaigns.
- These campaigns should be **investigated further or excluded** in any CPA/ROAS analysis that depends on CTR.

### High-CPA outliers (> 99th percentile, CPA > ~$19,670)

All five channels have approximately **2,000 campaigns** above the 99th percentile CPA — again uniformly distributed, confirming the dataset is synthetically balanced.

### Conversion Rate distribution
- Conversion rates range **1.0% – 15.0%** with a near-uniform distribution (flat histogram).
- The distribution is the same across all channels — no channel has a concentration at extreme values.

---

## Q4: What Patterns Do You Observe?

### Pattern 1: Near-perfect balance across channels
Every aggregate metric (impressions, clicks, conversions, cost, revenue, CTR, CPA, ROAS, profit margin) is within **< 1%** of the others across all 5 channels. This extreme balance is almost certainly the result of synthetic data generation and would **not** be seen in a real-world dataset.

**Business implication:** In a real scenario, statistical testing (Part 2) is designed to detect whether such small differences are real or noise. Here, the near-zero effect sizes will be an interesting test of statistical power.

### Pattern 2: CTR outlier uniformity suggests data artifact
The ~3% of campaigns with CTR > 0.5 are evenly split across all channels. In practice, Social Media might have legitimately higher CTR due to native ad formats, but not at this uniform rate. This suggests a **data quality caveat** to flag in any recommendation.

### Pattern 3: ROAS of ~5.0 across all channels
A consistent ROAS of 5.0 means every $1 of ad spend generates $5 in revenue — **100% uniform across channels**. In reality, ROAS varies dramatically by channel (Google Search typically 4–8×, Display 1–3×, Social 2–5×). This uniformity further confirms a synthetic/simulation origin.

### Pattern 4: No seasonal variation
The 7-day rolling average time series shows **flat, stable lines** for all channels throughout 2021 — no seasonality, no peaks around holidays. Real marketing data would show clear spikes (Black Friday, Q4 holiday season).

### Pattern 5: High profit margins (80%) are consistent
An 80% profit margin across all channels with no variation suggests the dataset was designed to approximate an e-commerce benchmarking scenario rather than a real measured dataset.

---

## Actionable Observations (with Caveats)

| Observation | Confidence | Caveat |
|---|---|---|
| Influencer has marginally highest ROAS (5.012) | Low | Difference is < 0.1%; likely noise |
| Display has marginally lowest CPA ($12,481) | Low | Difference is $37 vs next-best; not operationally meaningful |
| Search shows most variability in CPA/ROAS | Medium | Consistent across metrics but spread is small |
| ~3% of all campaigns have anomalously high CTR | High | Uniform pattern suggests data artifact, not a real channel signal |
| All channels have identical profit margins (~80%) | High | Confirms synthetic data; real channels would differ significantly |

> **Recommendation for Part 2:** Because channel differences are very small, statistical tests will be critical to determine significance. Given n ≈ 40,000 per group, even tiny differences may reach statistical significance — making **effect size (Cohen's d)** and **practical significance** more important than p-values alone.

---

## Files Produced (Step 3)

| File | Description |
|---|---|
| `step3_channel_summary.csv` | Aggregate metrics table by channel |
| `group_metrics_overview.png` | Horizontal bar charts: CPA, ROAS, Conv. Rate, Conversions, Cost, Profit |
| `group_distributions.png` | Histogram overlays + box plots for CPA, ROAS, Conversion Rate, CTR |
| `group_timeseries.png` | 7-day rolling averages of daily CPA and Conversion Rate by channel |
