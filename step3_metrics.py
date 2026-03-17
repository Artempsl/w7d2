"""
Step 3: Calculate Key Marketing Metrics
Derives per-campaign cost and revenue from CPA + ROI, then aggregates by channel.

Derivation logic (per campaign row):
  conversions   = Clicks * Conversion_Rate          (estimated conversions)
  campaign_cost = Acquisition_Cost * conversions    (CPA * conversions = total cost)
  campaign_rev  = ROI * campaign_cost               (ROI = revenue / cost)
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({"figure.dpi": 120})

# ── 1. Load cleaned data ─────────────────────────────────────────────────────
df = pd.read_csv("marketing_data.csv", parse_dates=["Date"])
GROUP_COL = "Campaign_Type"
channels  = sorted(df[GROUP_COL].unique())
palette   = dict(zip(channels, sns.color_palette("muted", n_colors=len(channels))))

print("=" * 65)
print("STEP 3: Key Marketing Metrics")
print("=" * 65)
print(f"Loaded {len(df):,} rows")

# ── 2. Per-campaign derived money metrics ────────────────────────────────────
df["conversions_est"]  = df["Clicks"] * df["Conversion_Rate"]
df["campaign_cost"]    = df["Acquisition_Cost"] * df["conversions_est"]
df["campaign_revenue"] = df["ROI"] * df["campaign_cost"]
df["campaign_profit"]  = df["campaign_revenue"] - df["campaign_cost"]

# ── 3. Aggregate by channel ───────────────────────────────────────────────────
agg = df.groupby(GROUP_COL).agg(
    campaigns      = ("Campaign_ID",      "count"),
    impressions    = ("Impressions",      "sum"),
    clicks         = ("Clicks",           "sum"),
    conversions    = ("conversions_est",  "sum"),
    total_cost     = ("campaign_cost",    "sum"),
    total_revenue  = ("campaign_revenue", "sum"),
).reset_index()

# Derived aggregate metrics
agg["CTR_agg"]          = agg["clicks"]      / agg["impressions"]
agg["conv_rate_agg"]    = agg["conversions"] / agg["clicks"]
agg["CPA_agg"]          = agg["total_cost"]  / agg["conversions"]
agg["ROAS_agg"]         = agg["total_revenue"] / agg["total_cost"]
agg["profit"]           = agg["total_revenue"] - agg["total_cost"]
agg["profit_margin"]    = agg["profit"] / agg["total_revenue"]

# Replace inf with NaN (guard against zero denominators)
agg.replace([np.inf, -np.inf], np.nan, inplace=True)

# ── 4. Display summary table ──────────────────────────────────────────────────
display_cols = {
    "Campaign_Type": "Channel",
    "campaigns":      "Campaigns",
    "impressions":    "Impressions",
    "clicks":         "Clicks",
    "conversions":    "Conversions",
    "total_cost":     "Total Cost ($)",
    "total_revenue":  "Total Revenue ($)",
    "CTR_agg":        "CTR",
    "conv_rate_agg":  "Conv. Rate",
    "CPA_agg":        "CPA ($)",
    "ROAS_agg":       "ROAS",
    "profit":         "Profit ($)",
    "profit_margin":  "Profit Margin",
}
summary = agg.rename(columns=display_cols)[list(display_cols.values())]

# Round
for col in ["CTR", "Conv. Rate", "ROAS", "Profit Margin"]:
    summary[col] = summary[col].round(4)
for col in ["CPA ($)", "Total Cost ($)", "Total Revenue ($)", "Profit ($)"]:
    summary[col] = summary[col].round(2)

print("\nAggregate metrics by channel:")
print(summary.to_string(index=False))

# Save summary to CSV
summary.to_csv("step3_channel_summary.csv", index=False)
print("\n✓ Saved: step3_channel_summary.csv")

# ── 5. Visualise: horizontal bar charts ──────────────────────────────────────
bar_metrics = [
    ("CPA_agg",         "CPA ($)",               "lower is better"),
    ("ROAS_agg",        "ROAS",                  "higher is better"),
    ("conv_rate_agg",   "Conversion Rate",       "higher is better"),
    ("conversions",     "Total Conversions",     "higher is better"),
    ("total_cost",      "Total Cost ($)",        "informational"),
    ("profit",          "Profit ($)",            "higher is better"),
]
n_plots = len(bar_metrics)
ncols = 2
nrows = (n_plots + 1) // ncols

fig, axes = plt.subplots(nrows, ncols, figsize=(14, nrows * 3.8))
axes = axes.flatten()
fig.suptitle("Channel Performance Overview — Aggregate Metrics", fontsize=14, fontweight="bold")

colors = [palette[ch] for ch in agg[GROUP_COL]]

for i, (col, title, note) in enumerate(bar_metrics):
    ax = axes[i]
    vals  = agg[col].values
    names = agg[GROUP_COL].values

    bars = ax.barh(names, vals, color=colors, edgecolor="white", height=0.6)

    # Zero line for profit
    if col == "profit":
        ax.axvline(0, color="black", linewidth=1.2, linestyle="--")

    # Value labels
    for bar, v in zip(bars, vals):
        if pd.isna(v):
            continue
        fmt = f"${v:,.0f}" if "($)" in title else (f"{v:.4f}" if v < 10 else f"{v:,.0f}")
        ax.text(bar.get_width() + abs(bar.get_width()) * 0.01,
                bar.get_y() + bar.get_height() / 2,
                fmt, va="center", ha="left", fontsize=8)

    ax.set_title(f"{title}\n({note})", fontweight="bold", fontsize=9)
    ax.set_xlabel(title, fontsize=8)
    ax.tick_params(axis="y", labelsize=8)
    ax.xaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"${x:,.0f}" if "($)" in title else f"{x:,.4g}")
    )

# Hide any unused subplot
for j in range(n_plots, len(axes)):
    axes[j].set_visible(False)

plt.tight_layout()
plt.savefig("group_metrics_overview.png", bbox_inches="tight")
plt.close()
print("✓ Saved: group_metrics_overview.png")

# ── 6. Distributions: histogram overlay + box plots ──────────────────────────
dist_metrics = [
    ("CPA",             "Cost Per Acquisition ($)"),
    ("ROAS",            "ROAS / ROI"),
    ("Conversion_Rate", "Conversion Rate"),
    ("CTR",             "Click-Through Rate"),
]

fig, axes = plt.subplots(2, len(dist_metrics), figsize=(18, 9))
fig.suptitle("Metric Distributions by Channel", fontsize=14, fontweight="bold")

alpha = 0.45
for col_i, (metric, label) in enumerate(dist_metrics):
    ax_hist = axes[0, col_i]
    ax_box  = axes[1, col_i]

    # --- Histogram overlay ---
    for ch in channels:
        data = df.loc[df[GROUP_COL] == ch, metric].dropna()
        ax_hist.hist(data, bins=40, alpha=alpha, label=ch,
                     color=palette[ch], edgecolor="none", density=True)
    ax_hist.set_title(label, fontweight="bold", fontsize=9)
    ax_hist.set_xlabel(label, fontsize=8)
    ax_hist.set_ylabel("Density", fontsize=8)
    ax_hist.tick_params(labelsize=7)
    if col_i == 0:
        ax_hist.legend(fontsize=7, loc="upper right")

    # --- Box plot ---
    data_list = [df.loc[df[GROUP_COL] == ch, metric].dropna().values for ch in channels]
    bp = ax_box.boxplot(data_list, labels=channels, patch_artist=True,
                        medianprops={"color": "black", "linewidth": 1.5},
                        flierprops={"marker": ".", "markersize": 2, "alpha": 0.3})
    for patch, ch in zip(bp["boxes"], channels):
        patch.set_facecolor(palette[ch])
        patch.set_alpha(0.75)
    ax_box.set_xlabel("Channel", fontsize=8)
    ax_box.set_ylabel(label, fontsize=8)
    ax_box.tick_params(axis="x", rotation=20, labelsize=7)
    ax_box.tick_params(axis="y", labelsize=7)

plt.tight_layout()
plt.savefig("group_distributions.png", bbox_inches="tight")
plt.close()
print("✓ Saved: group_distributions.png")

# ── 7. Per-day time series ────────────────────────────────────────────────────
daily = (
    df.groupby([GROUP_COL, "Date"])
    .agg(
        daily_conv   = ("conversions_est", "sum"),
        daily_cost   = ("campaign_cost",   "sum"),
        daily_clicks = ("Clicks",          "sum"),
        daily_conv_r = ("Conversion_Rate", "mean"),
    )
    .reset_index()
)
daily["daily_CPA"]      = daily["daily_cost"] / daily["daily_conv"]
daily["daily_conv_rate"] = daily["daily_conv_r"]
daily.replace([np.inf, -np.inf], np.nan, inplace=True)

# Time-series distribution plot (monthly boxplots of daily CPA)
daily["month"] = daily["Date"].dt.to_period("M").astype(str)

fig, axes = plt.subplots(1, 2, figsize=(16, 5))
fig.suptitle("Temporal Distributions — Daily Metrics by Channel", fontsize=13, fontweight="bold")

for ch in channels:
    sub = daily[daily[GROUP_COL] == ch].sort_values("Date")
    axes[0].plot(sub["Date"], sub["daily_CPA"].rolling(7).mean(),
                 label=ch, color=palette[ch], alpha=0.8, linewidth=1.2)
    axes[1].plot(sub["Date"], sub["daily_conv_rate"].rolling(7).mean(),
                 label=ch, color=palette[ch], alpha=0.8, linewidth=1.2)

axes[0].set_title("7-Day Rolling Avg — Daily CPA ($)", fontweight="bold")
axes[0].set_xlabel("Date"); axes[0].set_ylabel("CPA ($)")
axes[0].legend(fontsize=8); axes[0].tick_params(axis="x", rotation=20)

axes[1].set_title("7-Day Rolling Avg — Daily Conversion Rate", fontweight="bold")
axes[1].set_xlabel("Date"); axes[1].set_ylabel("Conversion Rate")
axes[1].legend(fontsize=8); axes[1].tick_params(axis="x", rotation=20)

plt.tight_layout()
plt.savefig("group_timeseries.png", bbox_inches="tight")
plt.close()
print("✓ Saved: group_timeseries.png")

# ── 8. Key insights printout ──────────────────────────────────────────────────
print("\n" + "=" * 65)
print("KEY INSIGHTS")
print("=" * 65)

best_cpa   = agg.loc[agg["CPA_agg"].idxmin(),   GROUP_COL]
worst_cpa  = agg.loc[agg["CPA_agg"].idxmax(),   GROUP_COL]
best_roas  = agg.loc[agg["ROAS_agg"].idxmax(),  GROUP_COL]
best_conv  = agg.loc[agg["conv_rate_agg"].idxmax(), GROUP_COL]
best_prof  = agg.loc[agg["profit"].idxmax(),    GROUP_COL]

print(f"\nBest CPA   (lowest cost per acquisition) : {best_cpa}")
print(f"Worst CPA  (highest cost per acquisition) : {worst_cpa}")
print(f"Best ROAS  (highest return)               : {best_roas}")
print(f"Best Conv. Rate                           : {best_conv}")
print(f"Highest Profit                            : {best_prof}")

print("\nVariability (std of CPA per campaign by channel):")
for ch in channels:
    s = df.loc[df[GROUP_COL] == ch, "CPA"].std()
    print(f"  {ch:15s}: ${s:,.2f}")

print("\nVariability (std of ROAS per campaign by channel):")
for ch in channels:
    s = df.loc[df[GROUP_COL] == ch, "ROAS"].std()
    print(f"  {ch:15s}: {s:.4f}")

print("\nOutlier check (campaigns with CTR > 0.5):")
outliers = df[df["CTR"] > 0.5]
print(outliers.groupby(GROUP_COL).size().to_string())

print("\n✓ All Step 3 tasks complete.")
