"""Generates marketing_lab.ipynb from scratch."""
import json, os

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {
            "display_name": "Python (w7d2-venv)",
            "language": "python",
            "name": "w7d2-venv"
        },
        "language_info": {
            "name": "python",
            "version": "3.14.2"
        }
    },
    "cells": []
}

def md(src):
    return {"cell_type": "markdown", "metadata": {}, "source": src, "id": None}

def code(src):
    return {"cell_type": "code", "metadata": {}, "execution_count": None,
            "outputs": [], "source": src, "id": None}

import uuid
cells_raw = [

md("""# Lab: Marketing Channel ROI Comparison — Step 2: Load & Explore Dataset

## Dataset Documentation

| Field | Details |
|---|---|
| **Name** | Marketing Campaign Performance Dataset |
| **Source** | Kaggle |
| **Author** | manishabhatt22 |
| **URL** | https://www.kaggle.com/datasets/manishabhatt22/marketing-campaign-performance-dataset |
| **Local path** | `archive/marketing_campaign_dataset.csv` |
| **Why chosen** | 200 000 campaign records across 5 channel types (Email, Search, Display, Social Media, Influencer) with conversion rates, acquisition costs, ROI, clicks and impressions — exactly the metrics needed for CPA/ROAS/CTR analysis and multi-group statistical comparison |

---"""),

md("## 1. Environment Setup & Imports"),

code("""import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import scipy
import scipy.stats as stats
import os
import warnings

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="muted")
pd.set_option("display.max_columns", 50)
pd.set_option("display.float_format", "{:.4f}".format)

print("Library versions:")
print(f"  numpy   {np.__version__}")
print(f"  pandas  {pd.__version__}")
print(f"  scipy   {scipy.__version__}")
print(f"  seaborn {sns.__version__}")"""),

md("## 2. Load Dataset from Local File"),

code(r"""CSV_PATH = "archive/marketing_campaign_dataset.csv"

if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(f"Dataset not found at: {CSV_PATH}")

df_raw = pd.read_csv(CSV_PATH)

print(f"✓ Loaded: {CSV_PATH}")
print(f"  Shape : {df_raw.shape[0]:,} rows × {df_raw.shape[1]} columns")
print(f"\nColumns:")
for col in df_raw.columns:
    print(f"  {col:25s}  {df_raw[col].dtype}")"""),

md("## 3. Initial Exploration"),

code("df_raw.head()"),

code("df_raw.info()"),

code("df_raw.describe()"),

md("## 4. Data Quality Check"),

code(r"""# Missing values
missing = df_raw.isnull().sum()
missing_pct = (missing / len(df_raw) * 100).round(2)
dq = pd.DataFrame({"missing_count": missing, "missing_pct": missing_pct})
dq_nonzero = dq[dq["missing_count"] > 0]

if dq_nonzero.empty:
    print("✓ No missing values in any column.")
else:
    print("Columns with missing values:")
    print(dq_nonzero.to_string())

# Duplicates
n_dupes = df_raw.duplicated().sum()
print(f"\nDuplicate rows: {n_dupes}")"""),

code(r"""# Categorical value counts
cat_cols = df_raw.select_dtypes(include="object").columns.tolist()
print(f"Categorical columns ({len(cat_cols)}): {cat_cols}\n")
for col in cat_cols:
    vc = df_raw[col].value_counts()
    print(f"  {col}  ({df_raw[col].nunique()} unique values):")
    print(vc.to_string(header=False))
    print()"""),

code(r"""# Raw samples of columns that need parsing
print("Acquisition_Cost raw samples:")
print(df_raw["Acquisition_Cost"].head(8).tolist())
print("\nDuration raw samples:")
print(df_raw["Duration"].head(8).tolist())
print("\nDate range:")
dates = pd.to_datetime(df_raw["Date"], errors="coerce")
print(f"  Min: {dates.min().date()}   Max: {dates.max().date()}")"""),

md("""## 5. Identify Grouping Variable & Available Metrics

We use **`Campaign_Type`** as primary grouping variable (5 channels).  
`Channel_Used` (6 platforms) is available as a secondary grouper.

### Columns requiring parsing before analysis
| Column | Raw format | Target format |
|---|---|---|
| `Acquisition_Cost` | `"$16,174.00"` | `float` (CPA) |
| `Duration` | `"30 days"` | `int` (days) |
| `Date` | `"2021-01-01"` | `datetime` |

### Metrics available after cleaning
| Metric | Source column | Notes |
|---|---|---|
| **CPA** | `Acquisition_Cost` | Cost per acquisition |
| **ROAS / ROI** | `ROI` | Return on ad spend proxy |
| **Conversion Rate** | `Conversion_Rate` | Already float 0–1 |
| **CTR** | `Clicks / Impressions` | Calculated |
| **Engagement** | `Engagement_Score` | Integer index |"""),

md("## 6. Data Cleaning & Feature Engineering"),

code(r"""df = df_raw.copy()

# --- 1. Standardise column names ---
df.columns = df.columns.str.strip().str.replace(" ", "_")

# --- 2. Drop duplicates ---
before = len(df)
df = df.drop_duplicates()
print(f"Dropped {before - len(df):,} duplicate rows  ({len(df):,} remain)")

# --- 3. Parse Acquisition_Cost: "$16,174.00" → float ---
df["Acquisition_Cost"] = (
    df["Acquisition_Cost"]
    .str.replace(r"[\$,]", "", regex=True)
    .astype(float)
)
print(f"Acquisition_Cost parsed — range: ${df['Acquisition_Cost'].min():,.2f} – ${df['Acquisition_Cost'].max():,.2f}")

# --- 4. Parse Duration: "30 days" → int ---
df["Duration_Days"] = df["Duration"].str.extract(r"(\d+)").astype(int)
print(f"Duration_Days parsed — unique values: {sorted(df['Duration_Days'].unique())}")

# --- 5. Parse Date ---
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
print(f"Date range: {df['Date'].min().date()} → {df['Date'].max().date()}")

# --- 6. Ensure numeric types ---
for col in ["Conversion_Rate", "ROI", "Clicks", "Impressions", "Engagement_Score"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

before = len(df)
df = df.dropna(subset=["Conversion_Rate", "ROI", "Acquisition_Cost", "Clicks", "Impressions"])
print(f"Dropped {before - len(df):,} rows after coerce  ({len(df):,} remain)")

# --- 7. Remove impossible values ---
before = len(df)
df = df[
    (df["Conversion_Rate"] >= 0) & (df["Conversion_Rate"] <= 1) &
    (df["Acquisition_Cost"] > 0) &
    (df["Impressions"] > 0) &
    (df["Clicks"] >= 0)
]
print(f"Dropped {before - len(df):,} rows with out-of-range values  ({len(df):,} remain)")

# --- 8. Derived metrics ---
df["CTR"] = df["Clicks"] / df["Impressions"]
median_cr = df["Conversion_Rate"].median()
df["High_Conversion"] = (df["Conversion_Rate"] > median_cr).astype(int)
df["CPA"]  = df["Acquisition_Cost"]
df["ROAS"] = df["ROI"]

print(f"\n✓ Cleaning complete: {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"  CTR calculated  (min={df['CTR'].min():.4f}, max={df['CTR'].max():.4f})")
print(f"  High_Conversion = Conversion_Rate > {median_cr:.4f}  (median threshold)")
print(f"  New columns: CTR, High_Conversion, CPA, ROAS, Duration_Days")"""),

md("""## 7. Group Summary Statistics

Verify that each channel has enough observations for statistical testing (target: ≥ 30 per group)."""),

code(r"""GROUP_COL = "Campaign_Type"
metrics   = ["CPA", "ROAS", "Conversion_Rate", "CTR"]

# Per-channel summary
group_stats = (
    df.groupby(GROUP_COL)[metrics]
    .agg(["count", "mean", "median", "std"])
    .round(4)
)
print("Per-channel summary statistics:")
print(group_stats.to_string())

# Sample sizes
counts = df[GROUP_COL].value_counts().sort_index()
print(f"\nSample sizes per channel:")
print(counts.to_string())
print(f"\nTotal campaigns : {len(df):,}")
print(f"Number of channels : {df[GROUP_COL].nunique()}")
min_n = counts.min()
print(f"Minimum per channel : {min_n:,}  {'✓ adequate for statistical testing' if min_n >= 30 else '✗ too small'}")"""),

md("## 8. Exploratory Visualisations"),

code(r"""channels = sorted(df[GROUP_COL].unique())
palette  = sns.color_palette("muted", n_colors=len(channels))

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Marketing Channel Performance — Distribution by Channel",
             fontsize=14, fontweight="bold")

plot_cfg = [
    ("CPA",             "Cost Per Acquisition ($)",  axes[0, 0]),
    ("ROAS",            "ROAS / ROI",                axes[0, 1]),
    ("Conversion_Rate", "Conversion Rate",           axes[1, 0]),
    ("CTR",             "Click-Through Rate",        axes[1, 1]),
]

for metric, ylabel, ax in plot_cfg:
    sns.boxplot(
        data=df, x=GROUP_COL, y=metric, order=channels,
        palette=palette, ax=ax,
        showfliers=True, flierprops={"marker": ".", "alpha": 0.2, "markersize": 2}
    )
    ax.set_title(ylabel, fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel(ylabel)
    ax.tick_params(axis="x", rotation=20)

plt.tight_layout()
plt.savefig("channel_distributions.png", dpi=120, bbox_inches="tight")
plt.show()
print("Saved: channel_distributions.png")"""),

code(r"""# Sample size bar chart
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.bar(counts.index, counts.values, color=palette, edgecolor="white")
ax.set_title("Sample Size per Marketing Channel", fontweight="bold")
ax.set_xlabel("Channel")
ax.set_ylabel("Number of Campaigns")
ax.tick_params(axis="x", rotation=20)
for bar in bars:
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 200,
            f"{int(bar.get_height()):,}", ha="center", va="bottom", fontsize=9)
plt.tight_layout()
plt.savefig("channel_sample_sizes.png", dpi=120, bbox_inches="tight")
plt.show()"""),

code(r"""# Correlation heatmap
numeric_cols = ["CPA", "ROAS", "Conversion_Rate", "CTR",
                "Clicks", "Impressions", "Engagement_Score"]
corr = df[numeric_cols].corr()

fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdYlGn", center=0,
            square=True, linewidths=0.5, ax=ax)
ax.set_title("Correlation Matrix — Key Marketing Metrics", fontweight="bold")
plt.tight_layout()
plt.savefig("metric_correlations.png", dpi=120, bbox_inches="tight")
plt.show()"""),

md("## 9. Save Cleaned Dataset"),

code(r"""OUTPUT_PATH = "marketing_data.csv"
df.to_csv(OUTPUT_PATH, index=False)
print(f"✓ Cleaned dataset saved to: {OUTPUT_PATH}")
print(f"  Shape    : {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"  Channels : {sorted(df[GROUP_COL].unique())}")
print(f"  Metrics  : {metrics}")
print(f"  New cols : CTR, High_Conversion, CPA, ROAS, Duration_Days")"""),

md("""## Step 2 — Summary

### What was done
| Step | Action | Result |
|---|---|---|
| Dataset loading | `pd.read_csv("archive/marketing_campaign_dataset.csv")` | 200 000 rows × 16 columns |
| Parsing | `Acquisition_Cost` ($-string → float), `Duration` (string → int days), `Date` (string → datetime) | 3 columns fixed |
| Quality check | Missing values, duplicates, out-of-range checks | ✓ No issues found |
| Feature engineering | `CTR = Clicks/Impressions`, `High_Conversion` flag, `CPA`/`ROAS` aliases | 5 new columns |
| Saved output | `marketing_data.csv` | Ready for Part 2 |

### Grouping variable
`Campaign_Type` — 5 channels: **Display, Email, Influencer, Search, Social Media** (~40 000 each)

### Metrics ready for statistical testing
| Metric | Type | Test to use (Part 2) |
|---|---|---|
| `CPA` | Continuous | Welch's t-test, Cohen's d |
| `ROAS` | Continuous | Welch's t-test, Cohen's d |
| `Conversion_Rate` | Continuous | Welch's t-test, Cohen's d |
| `CTR` | Continuous | Welch's t-test, Cohen's d |
| `High_Conversion` | Binary | Fisher's exact test |

> **Next:** Part 2 — pairwise statistical tests, Bonferroni / Benjamini–Hochberg correction, power analysis, and budget recommendations."""),
]

# Assign unique IDs and build the notebook cells
for cell in cells_raw:
    cell["id"] = uuid.uuid4().hex[:8]
    nb["cells"].append(cell)

out_path = "marketing_lab.ipynb"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

print(f"✓ Created {out_path}  ({len(nb['cells'])} cells, {os.path.getsize(out_path):,} bytes)")
