"""
Step 4: Compare Groups Using Independent t-tests

Metrics tested (5 chosen for business relevance):
  CPA              – Cost Per Acquisition: primary efficiency KPI
  ROAS             – Return on Ad Spend: revenue-efficiency KPI
  Conversion_Rate  – Campaign effectiveness (clicks → conversions)
  CTR              – Click-Through Rate (impressions → clicks)
  Engagement_Score – Audience engagement quality (integer 1–10)

All C(5,2) = 10 pairwise channel comparisons per metric → 50 tests total.
Cohen's d effect sizes: <0.2 negligible, <0.5 small, <0.8 medium, ≥0.8 large.
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from itertools import combinations
import warnings

warnings.filterwarnings("ignore")

# ── 0. Setup ─────────────────────────────────────────────────────────────────
df = pd.read_csv("marketing_data.csv")
GROUP_COL = "Campaign_Type"
channels  = sorted(df[GROUP_COL].unique())
palette   = dict(zip(channels, sns.color_palette("muted", n_colors=len(channels))))
ALPHA     = 0.05

METRICS = {
    "CPA":             "Cost Per Acquisition ($)",
    "ROAS":            "ROAS (Return on Ad Spend)",
    "Conversion_Rate": "Conversion Rate",
    "CTR":             "Click-Through Rate",
    "Engagement_Score":"Engagement Score",
}

print("=" * 70)
print("STEP 4: Pairwise t-test Comparisons")
print("=" * 70)
print(f"Channels : {channels}")
print(f"Metrics  : {list(METRICS.keys())}")
print(f"Pairs    : {len(list(combinations(channels, 2)))} per metric")
print(f"Total tests: {len(list(combinations(channels, 2))) * len(METRICS)}")

# ── 1. Pairwise t-tests ───────────────────────────────────────────────────────
def interpret_d(d):
    ad = abs(d)
    if ad < 0.2:  return "negligible"
    if ad < 0.5:  return "small"
    if ad < 0.8:  return "medium"
    return "large"

results = []

for metric, metric_label in METRICS.items():
    print(f"\n{'─'*70}")
    print(f"Metric: {metric_label}")
    print(f"{'─'*70}")

    # Clean data per metric
    clean = df[[GROUP_COL, metric]].replace([np.inf, -np.inf], np.nan).dropna()
    clean = clean[np.isfinite(clean[metric])]

    groups_data = {ch: clean.loc[clean[GROUP_COL] == ch, metric].values
                   for ch in channels}

    for ch_a, ch_b in combinations(channels, 2):
        a = groups_data[ch_a]
        b = groups_data[ch_b]

        t_stat, p_val = stats.ttest_ind(a, b, equal_var=False)  # Welch's t-test

        mean_a   = a.mean()
        mean_b   = b.mean()
        diff     = mean_b - mean_a
        pct_diff = (diff / mean_a) * 100 if mean_a != 0 else np.nan

        pooled_std = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
        cohens_d   = diff / pooled_std if pooled_std > 0 else 0.0
        eff_size   = interpret_d(cohens_d)
        sig        = p_val < ALPHA

        results.append({
            "metric":      metric,
            "metric_label":metric_label,
            "group_a":     ch_a,
            "group_b":     ch_b,
            "mean_a":      round(mean_a, 6),
            "mean_b":      round(mean_b, 6),
            "difference":  round(diff, 6),
            "pct_diff":    round(pct_diff, 4),
            "t_stat":      round(t_stat, 4),
            "p_value":     round(p_val, 6),
            "cohens_d":    round(cohens_d, 6),
            "effect_size": eff_size,
            "significant": sig,
        })

        sig_flag = "**SIG**" if sig else "      "
        print(f"  {ch_a:12s} vs {ch_b:12s} | "
              f"Δ={diff:+8.4f} ({pct_diff:+.2f}%) | "
              f"t={t_stat:7.3f} | p={p_val:.4f} | "
              f"d={cohens_d:+.4f} [{eff_size:10s}] {sig_flag}")

# ── 2. Results DataFrame ──────────────────────────────────────────────────────
results_df = pd.DataFrame(results)
results_df.to_csv("step4_ttest_results.csv", index=False)

print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)
total = len(results_df)
sig_count = results_df["significant"].sum()
print(f"Total comparisons : {total}")
print(f"Significant (p<{ALPHA}): {sig_count}  ({sig_count/total*100:.1f}%)")
print(f"\nSignificant by metric:")
for m in METRICS:
    sub  = results_df[results_df["metric"] == m]
    ns   = sub["significant"].sum()
    print(f"  {m:20s}: {ns}/{len(sub)}")

print(f"\nEffect size distribution:")
print(results_df["effect_size"].value_counts().to_string())
print(f"\n✓ Saved: step4_ttest_results.csv")

# ── 3. P-value heatmaps (one per metric) ─────────────────────────────────────
n_metrics = len(METRICS)
fig, axes  = plt.subplots(1, n_metrics, figsize=(6 * n_metrics, 5))
fig.suptitle("Pairwise t-test P-values by Channel\n(red = statistically significant, p < 0.05)",
             fontsize=13, fontweight="bold")

for ax, (metric, metric_label) in zip(axes, METRICS.items()):
    # Build symmetric matrix
    mat = pd.DataFrame(1.0, index=channels, columns=channels)
    sub = results_df[results_df["metric"] == metric]
    for _, row in sub.iterrows():
        mat.loc[row["group_a"], row["group_b"]] = row["p_value"]
        mat.loc[row["group_b"], row["group_a"]] = row["p_value"]

    sns.heatmap(
        mat, ax=ax,
        cmap="RdYlGn_r", vmin=0, vmax=0.10,
        annot=True, fmt=".4f", annot_kws={"size": 7},
        linewidths=0.5, square=True,
        cbar_kws={"label": "p-value", "shrink": 0.8},
        xticklabels=channels, yticklabels=channels,
    )
    ax.set_title(metric_label, fontsize=9, fontweight="bold")
    ax.tick_params(axis="x", rotation=30, labelsize=7)
    ax.tick_params(axis="y", rotation=0,  labelsize=7)

plt.tight_layout()
plt.savefig("metric_comparison_heatmap.png", dpi=130, bbox_inches="tight")
plt.close()
print("✓ Saved: metric_comparison_heatmap.png")

# ── 4. Cohen's d heatmaps ─────────────────────────────────────────────────────
fig, axes = plt.subplots(1, n_metrics, figsize=(6 * n_metrics, 5))
fig.suptitle("Cohen's d Effect Sizes by Channel\n(|d| < 0.2 negligible, < 0.5 small, < 0.8 medium, ≥ 0.8 large)",
             fontsize=13, fontweight="bold")

for ax, (metric, metric_label) in zip(axes, METRICS.items()):
    mat = pd.DataFrame(0.0, index=channels, columns=channels)
    sub = results_df[results_df["metric"] == metric]
    for _, row in sub.iterrows():
        mat.loc[row["group_a"], row["group_b"]] = abs(row["cohens_d"])
        mat.loc[row["group_b"], row["group_a"]] = abs(row["cohens_d"])

    sns.heatmap(
        mat, ax=ax,
        cmap="YlOrRd", vmin=0, vmax=0.5,
        annot=True, fmt=".4f", annot_kws={"size": 7},
        linewidths=0.5, square=True,
        cbar_kws={"label": "|Cohen's d|", "shrink": 0.8},
        xticklabels=channels, yticklabels=channels,
    )
    ax.set_title(metric_label, fontsize=9, fontweight="bold")
    ax.tick_params(axis="x", rotation=30, labelsize=7)
    ax.tick_params(axis="y", rotation=0,  labelsize=7)

plt.tight_layout()
plt.savefig("effect_size_heatmap.png", dpi=130, bbox_inches="tight")
plt.close()
print("✓ Saved: effect_size_heatmap.png")

# ── 5. Significance summary bar chart ────────────────────────────────────────
sig_by_metric = results_df.groupby("metric")["significant"].sum().reindex(METRICS.keys())
ns_by_metric  = (~results_df.groupby("metric")["significant"].transform("any")).groupby(
                  results_df["metric"]).sum()  # just total non-sig
total_pairs   = results_df.groupby("metric").size()

fig, ax = plt.subplots(figsize=(9, 4))
x = np.arange(len(METRICS))
w = 0.4
ax.bar(x - w/2, sig_by_metric.values,    width=w, label="Significant (p<0.05)", color="#e74c3c", alpha=0.85)
ax.bar(x + w/2, total_pairs.values - sig_by_metric.values, width=w,
       label="Not significant", color="#2ecc71", alpha=0.85)
ax.set_xticks(x)
ax.set_xticklabels(list(METRICS.values()), rotation=15, ha="right", fontsize=9)
ax.set_ylabel("Number of pairwise comparisons")
ax.set_title("Significant vs Non-Significant Comparisons per Metric\n(10 pairs per metric)",
             fontweight="bold")
ax.legend()
ax.axhline(10, color="grey", linestyle=":", linewidth=0.8)
for xi, sv in zip(x - w/2, sig_by_metric.values):
    ax.text(xi, sv + 0.1, str(int(sv)), ha="center", va="bottom", fontsize=8)
plt.tight_layout()
plt.savefig("step4_significance_summary.png", dpi=120, bbox_inches="tight")
plt.close()
print("✓ Saved: step4_significance_summary.png")

# ── 6. Print significant pairs detail ────────────────────────────────────────
sig_pairs = results_df[results_df["significant"]].sort_values(["metric","p_value"])
print(f"\nAll significant pairs ({len(sig_pairs)}):")
if len(sig_pairs):
    print(sig_pairs[["metric","group_a","group_b","mean_a","mean_b",
                      "pct_diff","p_value","cohens_d","effect_size"]].to_string(index=False))
else:
    print("  None — no pairs reached significance.")

print("\n✓ All Step 4 tasks complete.")
