"""
Step 2 verification script — runs all notebook logic and prints results.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import scipy.stats as stats
import os
import warnings

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="muted")
pd.set_option("display.max_columns", 50)
pd.set_option("display.float_format", "{:.4f}".format)

print("=" * 60)
print("STEP 2 VERIFICATION")
print("=" * 60)

# ── 1. Load ──────────────────────────────────────────────────
CSV_PATH = "archive/marketing_campaign_dataset.csv"
assert os.path.exists(CSV_PATH), f"File not found: {CSV_PATH}"

df_raw = pd.read_csv(CSV_PATH)
print(f"\n✓ Loaded: {CSV_PATH}")
print(f"  Shape : {df_raw.shape[0]:,} rows × {df_raw.shape[1]} columns")
print(f"  Columns: {df_raw.columns.tolist()}")

# ── 2. Data quality ──────────────────────────────────────────
missing = df_raw.isnull().sum().sum()
dupes   = df_raw.duplicated().sum()
print(f"\n  Missing values : {missing}")
print(f"  Duplicate rows : {dupes}")

print("\n  Categorical value counts:")
for col in df_raw.select_dtypes(include="object").columns:
    print(f"    {col}: {df_raw[col].nunique()} unique — {df_raw[col].value_counts().head(3).to_dict()}")

# ── 3. Clean ─────────────────────────────────────────────────
df = df_raw.copy()
df.columns = df.columns.str.strip().str.replace(" ", "_")
df = df.drop_duplicates()

# Parse Acquisition_Cost
df["Acquisition_Cost"] = (
    df["Acquisition_Cost"].str.replace(r"[\$,]", "", regex=True).astype(float)
)

# Parse Duration
df["Duration_Days"] = df["Duration"].str.extract(r"(\d+)").astype(int)

# Parse Date
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# Numeric coerce
for col in ["Conversion_Rate", "ROI", "Clicks", "Impressions", "Engagement_Score"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
df = df.dropna(subset=["Conversion_Rate", "ROI", "Acquisition_Cost", "Clicks", "Impressions"])

# Range checks
before = len(df)
df = df[
    (df["Conversion_Rate"] >= 0) & (df["Conversion_Rate"] <= 1) &
    (df["Acquisition_Cost"] > 0) &
    (df["Impressions"] > 0) &
    (df["Clicks"] >= 0)
]
print(f"\n✓ After cleaning: {len(df):,} rows (removed {before - len(df):,})")

# Derived metrics
df["CTR"] = df["Clicks"] / df["Impressions"]
median_cr = df["Conversion_Rate"].median()
df["High_Conversion"] = (df["Conversion_Rate"] > median_cr).astype(int)
df["CPA"]  = df["Acquisition_Cost"]
df["ROAS"] = df["ROI"]

print(f"  CTR range       : {df['CTR'].min():.4f} – {df['CTR'].max():.4f}")
print(f"  CPA range ($)   : {df['CPA'].min():,.2f} – {df['CPA'].max():,.2f}")
print(f"  ROAS range      : {df['ROAS'].min():.2f} – {df['ROAS'].max():.2f}")
print(f"  Conv_Rate range : {df['Conversion_Rate'].min():.4f} – {df['Conversion_Rate'].max():.4f}")

# ── 4. Group summary ─────────────────────────────────────────
GROUP_COL = "Campaign_Type"
metrics   = ["CPA", "ROAS", "Conversion_Rate", "CTR"]

counts = df[GROUP_COL].value_counts().sort_index()
print(f"\n✓ Sample sizes per channel:")
for ch, n in counts.items():
    print(f"  {ch:20s}: {n:,}")
min_n = counts.min()
print(f"  Min per channel : {min_n:,}  {'✓ adequate' if min_n >= 30 else '✗ too small'}")

group_means = df.groupby(GROUP_COL)[metrics].mean().round(4)
print(f"\n✓ Mean metrics per channel:")
print(group_means.to_string())

# ── 5. Visualisations ────────────────────────────────────────
channels = sorted(df[GROUP_COL].unique())
palette  = sns.color_palette("muted", n_colors=len(channels))

# Box plots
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
    sns.boxplot(data=df, x=GROUP_COL, y=metric, order=channels,
                palette=palette, ax=ax,
                showfliers=True, flierprops={"marker": ".", "alpha": 0.2, "markersize": 2})
    ax.set_title(ylabel, fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel(ylabel)
    ax.tick_params(axis="x", rotation=20)
plt.tight_layout()
plt.savefig("channel_distributions.png", dpi=120, bbox_inches="tight")
plt.close()
print("\n✓ Saved: channel_distributions.png")

# Sample size bars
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
plt.close()
print("✓ Saved: channel_sample_sizes.png")

# Correlation heatmap
numeric_cols = ["CPA", "ROAS", "Conversion_Rate", "CTR", "Clicks", "Impressions", "Engagement_Score"]
corr = df[numeric_cols].corr()
fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdYlGn", center=0,
            square=True, linewidths=0.5, ax=ax)
ax.set_title("Correlation Matrix — Key Marketing Metrics", fontweight="bold")
plt.tight_layout()
plt.savefig("metric_correlations.png", dpi=120, bbox_inches="tight")
plt.close()
print("✓ Saved: metric_correlations.png")

# ── 6. Save CSV ──────────────────────────────────────────────
df.to_csv("marketing_data.csv", index=False)
print(f"\n✓ Saved: marketing_data.csv  ({len(df):,} rows × {df.shape[1]} columns)")

print("\n" + "=" * 60)
print("ALL STEP 2 TASKS COMPLETED SUCCESSFULLY")
print("=" * 60)
