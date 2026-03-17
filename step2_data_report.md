# Step 2: Data Preparation Report

**Dataset:** Marketing Campaign Performance Dataset  
**Source:** Kaggle — manishabhatt22  
**URL:** https://www.kaggle.com/datasets/manishabhatt22/marketing-campaign-performance-dataset  
**Local file:** `archive/marketing_campaign_dataset.csv`  
**Output file:** `marketing_data.csv`

---

## Transformations Applied

### 1. Column Name Standardisation
All column names were stripped of leading/trailing whitespace and internal spaces replaced with underscores.  
*Example:* no changes were needed — original names were already clean.

### 2. Duplicate Row Removal
Checked for exact duplicate rows across all 16 columns.  
**Result:** 0 duplicate rows found — no rows removed.

### 3. `Acquisition_Cost` — String → Float
Raw format: `"$16,174.00"` (dollar sign + comma-formatted number as a string).  
Transformation: stripped `$` and `,` characters, then cast to `float64`.  
```python
df["Acquisition_Cost"] = (
    df["Acquisition_Cost"]
    .str.replace(r"[\$,]", "", regex=True)
    .astype(float)
)
```
**Result:** values now in range `$5,000.00 – $20,000.00`.

### 4. `Duration` — String → Integer Days
Raw format: `"30 days"`, `"45 days"`, `"60 days"`, `"15 days"`.  
Transformation: extracted the numeric part via regex, cast to `int`.  
```python
df["Duration_Days"] = df["Duration"].str.extract(r"(\d+)").astype(int)
```
**Result:** new column `Duration_Days` with values `{15, 30, 45, 60}`.

### 5. `Date` — String → datetime
Raw format: `"2021-01-01"` (ISO 8601 string).  
Transformation: `pd.to_datetime()` with `errors="coerce"`.  
**Result:** date column parsed, no invalid dates found.

### 6. Numeric Type Coercion
Columns `Conversion_Rate`, `ROI`, `Clicks`, `Impressions`, `Engagement_Score` were explicitly cast to `float64` / `int64` using `pd.to_numeric(..., errors="coerce")`.  
**Result:** 0 rows dropped (all values were already numeric).

### 7. Out-of-Range Value Removal
Applied the following domain-validity filters:

| Column | Condition | Rows removed |
|---|---|---|
| `Conversion_Rate` | Must be in `[0.0, 1.0]` | 0 |
| `Acquisition_Cost` | Must be `> 0` | 0 |
| `Impressions` | Must be `> 0` | 0 |
| `Clicks` | Must be `>= 0` | 0 |

**Total rows removed by range checks:** 0

### 8. Derived Metrics (Feature Engineering)
Three new analysis columns and two alias columns were created:

| New Column | Formula | Purpose |
|---|---|---|
| `CTR` | `Clicks / Impressions` | Click-through rate |
| `High_Conversion` | `1 if Conversion_Rate > median, else 0` | Binary outcome for Fisher's exact test |
| `Duration_Days` | extracted from `Duration` string | Numeric campaign length |
| `CPA` | alias for `Acquisition_Cost` | Standard marketing label |
| `ROAS` | alias for `ROI` | Standard marketing label |

Median threshold used for `High_Conversion`: **0.08**

---

## Summary Statistics

### Dataset Overview

| Property | Value |
|---|---|
| Original shape | 200,000 rows × 16 columns |
| Final shape | 200,000 rows × 21 columns |
| Rows removed | 0 |
| Missing values | 0 |
| Duplicate rows | 0 |
| Date range | 2021-01-01 → 2021-12-31 (full calendar year) |
| Campaign durations | 15, 30, 45, 60 days |

### Sample Sizes per Channel (Grouping Variable: `Campaign_Type`)

| Channel | N | Share |
|---|---|---|
| Display | 39,987 | 20.0% |
| Email | 39,870 | 19.9% |
| Influencer | 40,169 | 20.1% |
| Search | 40,157 | 20.1% |
| Social Media | 39,817 | 19.9% |
| **Total** | **200,000** | **100%** |

> The dataset is **well-balanced** — all 5 channels have approximately equal representation (~40,000 campaigns each). This is ideal for unbiased pairwise statistical comparisons.

### Metric Summary Statistics (all 200,000 campaigns)

| Metric | Min | 25th pct | Median | Mean | 75th pct | Max | Std |
|---|---|---|---|---|---|---|---|
| **CPA ($)** | 5,000 | 8,740 | 12,497 | 12,504 | 16,264 | 20,000 | 4,338 |
| **ROAS** | 2.00 | 3.50 | 5.01 | 5.00 | 6.51 | 8.00 | 1.73 |
| **Conversion Rate** | 0.010 | 0.050 | 0.080 | 0.080 | 0.120 | 0.150 | 0.041 |
| **CTR** | 0.010 | 0.059 | 0.100 | 0.140 | 0.170 | 0.992 | 0.131 |
| **Engagement Score** | 1 | 3 | 5 | 5.49 | 8 | 10 | 2.87 |

### Mean Metrics per Channel

| Channel | CPA ($) | ROAS | Conv. Rate | CTR |
|---|---|---|---|---|
| Display | 12,508 | 5.007 | 0.0801 | 0.1413 |
| Email | 12,495 | 4.994 | 0.0798 | 0.1395 |
| Influencer | 12,507 | 5.011 | 0.0803 | 0.1403 |
| Search | 12,499 | 5.008 | 0.0800 | 0.1399 |
| Social Media | 12,513 | 4.992 | 0.0801 | 0.1410 |

> **Note:** Mean differences between channels are very small. Statistical testing in Part 2 is essential to determine whether any observed differences are significant or due to random variation.

---

## Files Produced

| File | Description |
|---|---|
| `marketing_data.csv` | Cleaned dataset with all derived metrics (200,000 × 21) |
| `channel_distributions.png` | Box plots of CPA, ROAS, Conversion Rate, CTR by channel |
| `channel_sample_sizes.png` | Bar chart of campaign counts per channel |
| `metric_correlations.png` | Pearson correlation heatmap of key metrics |
