"""Appends Step 3 cells to marketing_lab.ipynb."""
import json, uuid, os

with open("marketing_lab.ipynb", encoding="utf-8") as f:
    nb = json.load(f)

def md(src):
    return {"cell_type": "markdown", "metadata": {}, "source": src, "id": uuid.uuid4().hex[:8]}

def code(src):
    return {"cell_type": "code", "metadata": {}, "execution_count": None,
            "outputs": [], "source": src, "id": uuid.uuid4().hex[:8]}

step3_cells = [

md("---\n# Step 3: Calculate Key Marketing Metrics"),

md("""## Metric Derivation Logic

The dataset stores `Acquisition_Cost` as **CPA** (cost per acquisition) and `ROI` as return on ad spend.  
Raw "cost" and "revenue" totals are reconstructed per campaign:

| Derived column | Formula |
|---|---|
| `conversions_est` | `Clicks × Conversion_Rate` |
| `campaign_cost` | `Acquisition_Cost × conversions_est` &nbsp;*(CPA × conversions = total spend)* |
| `campaign_revenue` | `ROI × campaign_cost` &nbsp;*(ROI = revenue / cost)* |
| `campaign_profit` | `campaign_revenue − campaign_cost` |"""),

code(r"""import numpy as np
import matplotlib.ticker as mticker

# --- Per-campaign money metrics ---
df["conversions_est"]  = df["Clicks"] * df["Conversion_Rate"]
df["campaign_cost"]    = df["Acquisition_Cost"] * df["conversions_est"]
df["campaign_revenue"] = df["ROI"] * df["campaign_cost"]
df["campaign_profit"]  = df["campaign_revenue"] - df["campaign_cost"]

print("Sample (first 3 rows):")
df[["Campaign_Type","Clicks","Conversion_Rate","Acquisition_Cost",
    "ROI","conversions_est","campaign_cost","campaign_revenue","campaign_profit"]].head(3)"""),

md("## 3.1 Aggregate Metrics by Channel"),

code(r"""agg = df.groupby(GROUP_COL).agg(
    campaigns      = ("Campaign_ID",      "count"),
    impressions    = ("Impressions",      "sum"),
    clicks         = ("Clicks",           "sum"),
    conversions    = ("conversions_est",  "sum"),
    total_cost     = ("campaign_cost",    "sum"),
    total_revenue  = ("campaign_revenue", "sum"),
).reset_index()

# Derived aggregate metrics
agg["CTR_agg"]       = agg["clicks"]        / agg["impressions"]
agg["conv_rate_agg"] = agg["conversions"]   / agg["clicks"]
agg["CPA_agg"]       = agg["total_cost"]    / agg["conversions"]
agg["ROAS_agg"]      = agg["total_revenue"] / agg["total_cost"]
agg["profit"]        = agg["total_revenue"] - agg["total_cost"]
agg["profit_margin"] = agg["profit"]        / agg["total_revenue"]

# Guard: replace any inf with NaN
agg.replace([np.inf, -np.inf], np.nan, inplace=True)

print("Aggregate metrics by channel (rounded):")
agg.round(4)"""),

code(r"""# Formatted summary table
display_cols = {
    GROUP_COL:       "Channel",
    "campaigns":     "Campaigns",
    "impressions":   "Impressions",
    "clicks":        "Clicks",
    "conversions":   "Conversions",
    "total_cost":    "Total Cost ($)",
    "total_revenue": "Total Revenue ($)",
    "CTR_agg":       "CTR",
    "conv_rate_agg": "Conv. Rate",
    "CPA_agg":       "CPA ($)",
    "ROAS_agg":      "ROAS",
    "profit":        "Profit ($)",
    "profit_margin": "Profit Margin",
}
summary = agg.rename(columns=display_cols)[list(display_cols.values())]
for col in ["CTR", "Conv. Rate", "ROAS", "Profit Margin"]:
    summary[col] = summary[col].round(4)
for col in ["CPA ($)", "Total Cost ($)", "Total Revenue ($)", "Profit ($)"]:
    summary[col] = summary[col].round(2)

summary.to_csv("step3_channel_summary.csv", index=False)
print("Saved: step3_channel_summary.csv\n")
summary"""),

md("## 3.2 Horizontal Bar Charts — Group Performance Overview"),

code(r"""bar_metrics = [
    ("CPA_agg",       "CPA ($)",           "lower is better"),
    ("ROAS_agg",      "ROAS",              "higher is better"),
    ("conv_rate_agg", "Conversion Rate",   "higher is better"),
    ("conversions",   "Total Conversions", "higher is better"),
    ("total_cost",    "Total Cost ($)",    "informational"),
    ("profit",        "Profit ($)",        "higher is better"),
]

n_plots = len(bar_metrics)
ncols, nrows = 2, (n_plots + 1) // 2
ch_colors = [palette[ch] for ch in agg[GROUP_COL]]

fig, axes = plt.subplots(nrows, ncols, figsize=(14, nrows * 3.8))
axes = axes.flatten()
fig.suptitle("Channel Performance Overview — Aggregate Metrics",
             fontsize=14, fontweight="bold")

for i, (col, title, note) in enumerate(bar_metrics):
    ax   = axes[i]
    vals = agg[col].values
    nms  = agg[GROUP_COL].values
    bars = ax.barh(nms, vals, color=ch_colors, edgecolor="white", height=0.6)
    if col == "profit":
        ax.axvline(0, color="black", linewidth=1.2, linestyle="--")
    for bar, v in zip(bars, vals):
        if pd.isna(v): continue
        fmt = f"${v:,.0f}" if "($)" in title else (f"{v:.4f}" if v < 10 else f"{v:,.0f}")
        ax.text(bar.get_width() + abs(bar.get_width()) * 0.01,
                bar.get_y() + bar.get_height() / 2,
                fmt, va="center", ha="left", fontsize=8)
    ax.set_title(f"{title}\n({note})", fontweight="bold", fontsize=9)
    ax.set_xlabel(title, fontsize=8)
    ax.tick_params(axis="y", labelsize=8)

for j in range(n_plots, len(axes)):
    axes[j].set_visible(False)

plt.tight_layout()
plt.savefig("group_metrics_overview.png", bbox_inches="tight")
plt.show()
print("Saved: group_metrics_overview.png")"""),

md("## 3.3 Distribution Plots — Histogram Overlay & Box Plots"),

code(r"""dist_metrics = [
    ("CPA",             "CPA ($)"),
    ("ROAS",            "ROAS / ROI"),
    ("Conversion_Rate", "Conversion Rate"),
    ("CTR",             "CTR"),
]

fig, axes = plt.subplots(2, len(dist_metrics), figsize=(18, 9))
fig.suptitle("Metric Distributions by Channel", fontsize=14, fontweight="bold")

alpha = 0.45
for ci, (metric, label) in enumerate(dist_metrics):
    ax_hist = axes[0, ci]
    ax_box  = axes[1, ci]

    # Histogram overlay
    for ch in channels:
        data = df.loc[df[GROUP_COL] == ch, metric].dropna()
        ax_hist.hist(data, bins=40, alpha=alpha, label=ch,
                     color=palette[ch], edgecolor="none", density=True)
    ax_hist.set_title(label, fontweight="bold", fontsize=9)
    ax_hist.set_xlabel(label, fontsize=8)
    ax_hist.set_ylabel("Density", fontsize=8)
    ax_hist.tick_params(labelsize=7)
    if ci == 0:
        ax_hist.legend(fontsize=7)

    # Box plot
    data_list = [df.loc[df[GROUP_COL] == ch, metric].dropna().values for ch in channels]
    bp = ax_box.boxplot(data_list, labels=channels, patch_artist=True,
                        medianprops={"color": "black", "linewidth": 1.5},
                        flierprops={"marker": ".", "markersize": 2, "alpha": 0.3})
    for patch, ch in zip(bp["boxes"], channels):
        patch.set_facecolor(palette[ch]); patch.set_alpha(0.75)
    ax_box.set_xlabel("Channel", fontsize=8)
    ax_box.set_ylabel(label, fontsize=8)
    ax_box.tick_params(axis="x", rotation=20, labelsize=7)
    ax_box.tick_params(axis="y", labelsize=7)

plt.tight_layout()
plt.savefig("group_distributions.png", bbox_inches="tight")
plt.show()
print("Saved: group_distributions.png")"""),

md("## 3.4 Time Series — Daily Metrics by Channel"),

code(r"""# Per-day aggregates
daily = (
    df.groupby([GROUP_COL, "Date"])
    .agg(
        daily_conv    = ("conversions_est", "sum"),
        daily_cost    = ("campaign_cost",   "sum"),
        daily_conv_r  = ("Conversion_Rate", "mean"),
    )
    .reset_index()
)
daily["daily_CPA"]       = (daily["daily_cost"] / daily["daily_conv"]).replace([np.inf, -np.inf], np.nan)
daily["daily_conv_rate"] = daily["daily_conv_r"]

fig, axes = plt.subplots(1, 2, figsize=(16, 5))
fig.suptitle("Temporal Distributions — 7-Day Rolling Average by Channel",
             fontsize=13, fontweight="bold")

for ch in channels:
    sub = daily[daily[GROUP_COL] == ch].sort_values("Date")
    axes[0].plot(sub["Date"], sub["daily_CPA"].rolling(7).mean(),
                 label=ch, color=palette[ch], alpha=0.85, linewidth=1.2)
    axes[1].plot(sub["Date"], sub["daily_conv_rate"].rolling(7).mean(),
                 label=ch, color=palette[ch], alpha=0.85, linewidth=1.2)

for ax, title, ylabel in [
    (axes[0], "Daily CPA ($) — 7-day rolling mean", "CPA ($)"),
    (axes[1], "Daily Conversion Rate — 7-day rolling mean", "Conversion Rate"),
]:
    ax.set_title(title, fontweight="bold")
    ax.set_xlabel("Date"); ax.set_ylabel(ylabel)
    ax.legend(fontsize=8); ax.tick_params(axis="x", rotation=20)

plt.tight_layout()
plt.savefig("group_timeseries.png", bbox_inches="tight")
plt.show()
print("Saved: group_timeseries.png")"""),

md("## 3.5 Variability & Outlier Summary"),

code(r"""print("=== Variability — Std Dev of per-campaign metrics by channel ===\n")
var_stats = df.groupby(GROUP_COL)[["CPA","ROAS","Conversion_Rate","CTR"]].std().round(4)
print(var_stats.to_string())

print("\n=== Outliers — campaigns with CTR > 0.5 (top-tail anomalies) ===")
outliers = df[df["CTR"] > 0.5]
print(f"Total outlier campaigns: {len(outliers):,}  ({len(outliers)/len(df)*100:.2f}% of all)")
print(outliers.groupby(GROUP_COL).size().rename("count").to_string())

print("\n=== Outliers — campaigns with CPA > Q99 ===")
q99 = df["CPA"].quantile(0.99)
high_cpa = df[df["CPA"] > q99]
print(f"CPA > ${q99:,.2f}:")
print(high_cpa.groupby(GROUP_COL).size().rename("count").to_string())"""),

]

nb["cells"].extend(step3_cells)

with open("marketing_lab.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

print(f"✓ marketing_lab.ipynb updated — {len(nb['cells'])} cells total")
