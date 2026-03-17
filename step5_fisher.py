"""
Step 5 — Fisher's Exact Test on binary conversion outcomes across marketing channels.

Binary framing:
  - Total attempts = Clicks (row-level)
  - Conversions    = round(Clicks × Conversion_Rate)  [integer estimate]
  - Non-conversions = Clicks − Conversions

Aggregated per channel for the contingency table.
"""

import pandas as pd
import numpy as np
from scipy import stats
from itertools import combinations
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# ── 1. Load & prepare ────────────────────────────────────────────────────────
df = pd.read_csv('marketing_data.csv')

# Reconstruct integer conversion count
df['conversions_est'] = (df['Clicks'] * df['Conversion_Rate']).round().astype(int)
df['non_conversions']  = df['Clicks'] - df['conversions_est']

print(f"Loaded: {df.shape[0]:,} rows")
print(f"Sample row: Clicks={df['Clicks'].iloc[0]}, "
      f"Conv_Rate={df['Conversion_Rate'].iloc[0]:.4f}, "
      f"conversions_est={df['conversions_est'].iloc[0]}")

# ── 2. Aggregate by channel ──────────────────────────────────────────────────
agg = (
    df.groupby('Campaign_Type')
      .agg(
          Conversions      = ('conversions_est', 'sum'),
          Total_Clicks     = ('Clicks', 'sum'),
      )
      .reset_index()
)
agg['Non_Conversions'] = agg['Total_Clicks'] - agg['Conversions']
agg['Conversion_Rate'] = agg['Conversions'] / agg['Total_Clicks']
agg = agg.sort_values('Conversion_Rate', ascending=False).reset_index(drop=True)

print("\n── Aggregated Channel Summary ─────────────────────────────────")
print(agg[['Campaign_Type','Conversions','Total_Clicks','Non_Conversions','Conversion_Rate']]
      .to_string(index=False))

# ── 3. Fisher's exact test for all channel pairs ─────────────────────────────
channels = agg['Campaign_Type'].tolist()
records  = []

for ch_a, ch_b in combinations(channels, 2):
    row_a = agg[agg['Campaign_Type'] == ch_a].iloc[0]
    row_b = agg[agg['Campaign_Type'] == ch_b].iloc[0]

    table = [
        [int(row_a['Conversions']),    int(row_a['Non_Conversions'])],
        [int(row_b['Conversions']),    int(row_b['Non_Conversions'])],
    ]

    odds_ratio, p_value = stats.fisher_exact(table, alternative='two-sided')

    rate_a = row_a['Conversion_Rate']
    rate_b = row_b['Conversion_Rate']
    diff   = rate_a - rate_b
    pct_diff = 100 * diff / rate_b if rate_b else float('nan')

    records.append({
        'Channel_A':          ch_a,
        'Channel_B':          ch_b,
        'Conversions_A':      int(row_a['Conversions']),
        'Total_Clicks_A':     int(row_a['Total_Clicks']),
        'Rate_A':             round(rate_a, 6),
        'Conversions_B':      int(row_b['Conversions']),
        'Total_Clicks_B':     int(row_b['Total_Clicks']),
        'Rate_B':             round(rate_b, 6),
        'Difference':         round(diff, 6),
        'Pct_Diff':           round(pct_diff, 4),
        'Odds_Ratio':         round(odds_ratio, 6),
        'p_value':            round(p_value, 8),
        'Significant':        p_value < 0.05,
    })

    print(f"\n{ch_a} vs {ch_b}")
    print(f"  Contingency table  : {table}")
    print(f"  Rate A = {rate_a:.6f}  |  Rate B = {rate_b:.6f}")
    print(f"  Difference         : {diff:+.6f}  ({pct_diff:+.4f}%)")
    print(f"  Odds ratio         : {odds_ratio:.6f}")
    print(f"  p-value            : {p_value:.8f}  {'*** SIGNIFICANT ***' if p_value < 0.05 else ''}")

results = pd.DataFrame(records)

print("\n\n── Summary ─────────────────────────────────────────────────────")
print(f"Total comparisons    : {len(results)}")
print(f"Significant (p<0.05) : {results['Significant'].sum()}  ({results['Significant'].mean()*100:.1f}%)")
print("\nAll pairs sorted by p-value:")
print(results[['Channel_A','Channel_B','Rate_A','Rate_B','Pct_Diff','Odds_Ratio','p_value','Significant']]
      .sort_values('p_value')
      .to_string(index=False))

# ── 4. Save CSV ──────────────────────────────────────────────────────────────
results.to_csv('step5_fisher_results.csv', index=False)
print("\nSaved: step5_fisher_results.csv")

# ── 5. Horizontal bar chart — conversion rates by channel ────────────────────
fig, ax = plt.subplots(figsize=(10, 6))

plot_df = agg.sort_values('Total_Clicks', ascending=True)  # sort by count
colors  = ['#2196F3', '#4CAF50', '#FF9800', '#E91E63', '#9C27B0']
bar_colors = colors[:len(plot_df)]

bars = ax.barh(
    plot_df['Campaign_Type'],
    plot_df['Conversion_Rate'] * 100,
    color=bar_colors,
    edgecolor='white',
    height=0.6,
)

# Value labels
for bar, rate in zip(bars, plot_df['Conversion_Rate']):
    ax.text(
        bar.get_width() + 0.02,
        bar.get_y() + bar.get_height() / 2,
        f"{rate*100:.3f}%",
        va='center', ha='left', fontsize=11, fontweight='bold'
    )

overall_rate = agg['Conversions'].sum() / agg['Total_Clicks'].sum()
ax.axvline(overall_rate * 100, color='red', linestyle='--', linewidth=1.5,
           label=f'Overall average: {overall_rate*100:.3f}%')

ax.set_xlabel('Conversion Rate (%)', fontsize=12)
ax.set_title('Conversion Rate by Marketing Channel\n(Fisher\'s Exact Test — Binary Outcomes)',
             fontsize=13, fontweight='bold')
ax.legend(fontsize=10)
ax.set_xlim(0, plot_df['Conversion_Rate'].max() * 100 * 1.2)
plt.tight_layout()
plt.savefig('rate_comparison.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: rate_comparison.png")

# ── 6. Forest-plot-style p-value comparison ──────────────────────────────────
fig2, ax2 = plt.subplots(figsize=(10, 7))

labels = [f"{r['Channel_A'][:4]} vs {r['Channel_B'][:4]}" for _, r in results.iterrows()]
pvals  = results['p_value'].values
sig    = results['Significant'].values
bar_c  = ['#d32f2f' if s else '#1976D2' for s in sig]

y_pos  = np.arange(len(labels))
ax2.barh(y_pos, -np.log10(pvals), color=bar_c, edgecolor='white', height=0.6)
ax2.axvline(-np.log10(0.05), color='black', linestyle='--', linewidth=1.5,
            label='p = 0.05 threshold')
ax2.set_yticks(y_pos)
ax2.set_yticklabels(labels, fontsize=10)
ax2.set_xlabel('−log₁₀(p-value)  [higher = more significant]', fontsize=11)
ax2.set_title("Fisher's Exact Test: −log₁₀(p-value) per Channel Pair",
              fontsize=13, fontweight='bold')
ax2.legend(fontsize=10)

for i, (pv, s) in enumerate(zip(pvals, sig)):
    ax2.text(-np.log10(pv) + 0.05, i, f"p={pv:.5f}", va='center', fontsize=8.5,
             color='darkred' if s else 'navy')

plt.tight_layout()
plt.savefig('step5_pvalue_plot.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: step5_pvalue_plot.png")
