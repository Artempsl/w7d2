"""
Step 7 — Power Analysis for CPA differences across marketing channels.

Framework:
  • Empirical simulation-based power for CPA t-tests
  • Power curves for effect sizes 5 / 10 / 15 / 20 %
  • Sample sizes: 30, 60, 90, 120, 180 days of data
  • Minimum days for 80 % power
  • Assessment of adequacy for the Fisher-significant pairs (conversion rate)
"""

import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import warnings
warnings.filterwarnings('ignore')

RNG   = np.random.default_rng(42)
ALPHA = 0.05

# ── 1. Empirical parameters from data ────────────────────────────────────────
df        = pd.read_csv('marketing_data.csv')
BASE_CPA  = df['CPA'].mean()          # ≈ 12,505
STD_CPA   = df['CPA'].std()           # ≈ 4,337
CV        = STD_CPA / BASE_CPA        # coefficient of variation  ≈ 0.347

# Conversion rate parameters (for adequacy section)
conv_df   = pd.read_csv('step6_conv_corrected.csv')
sig_pairs = conv_df[conv_df['significant_fdr']].copy()

BASE_CONV = df['Conversion_Rate'].mean()
STD_CONV  = df['Conversion_Rate'].std()

print(f"Base CPA  : {BASE_CPA:,.2f}")
print(f"Std  CPA  : {STD_CPA:,.2f}  (CV = {CV:.3f})")
print(f"Base Conv : {BASE_CONV:.6f}")
print(f"Std  Conv : {STD_CONV:.6f}")

# ── 2. Core simulation function ───────────────────────────────────────────────
def empirical_power_cpa(true_diff_pct, base_cpa, n_days, n_sim=1000, alpha=0.05):
    """
    Simulate n_sim A/B experiments. Each experiment draws n_days daily CPA values
    for channel A (mean = base_cpa, std = base_cpa × 0.15)  ← per task spec
    and channel B (mean = base_cpa × (1 + true_diff_pct / 100)).
    Values are clipped at ± 50 % of base_cpa (floor = 0.5 × base, ceil = 1.5 × base).
    Returns fraction of simulations where t-test rejects H0 (the power estimate).
    """
    std    = base_cpa * 0.15
    floor_ = base_cpa * 0.50
    ceil_  = base_cpa * 1.50
    mean_b = base_cpa * (1 + true_diff_pct / 100)

    rejections = 0
    for _ in range(n_sim):
        a = np.clip(RNG.normal(base_cpa, std, n_days), floor_, ceil_)
        b = np.clip(RNG.normal(mean_b,   std, n_days), floor_, ceil_)
        _, p = stats.ttest_ind(a, b, equal_var=False)
        if p < alpha:
            rejections += 1
    return rejections / n_sim


def empirical_power_conv(true_diff_abs, base_rate, n_obs, n_sim=1000, alpha=0.05):
    """
    Binary conversion power simulation using Fisher's exact test.
    n_obs: number of click events per channel.
    true_diff_abs: absolute difference in conversion rate.
    """
    rate_b = base_rate + true_diff_abs
    rate_b = min(max(rate_b, 0.001), 0.999)

    rejections = 0
    for _ in range(n_sim):
        conv_a = RNG.binomial(n_obs, base_rate)
        conv_b = RNG.binomial(n_obs, rate_b)
        table  = [[conv_a, n_obs - conv_a], [conv_b, n_obs - conv_b]]
        _, p   = stats.fisher_exact(table, alternative='two-sided')
        if p < alpha:
            rejections += 1
    return rejections / n_sim

# ── 3. Power grid — CPA ───────────────────────────────────────────────────────
effect_sizes = [5, 10, 15, 20]        # % differences
sample_sizes = [30, 60, 90, 120, 180] # days

print("\nCalculating CPA power grid (this may take ~30 s) ...")
records = []
for eff in effect_sizes:
    for n in sample_sizes:
        pwr = empirical_power_cpa(eff, BASE_CPA, n, n_sim=2000)
        records.append({'effect_size_pct': eff, 'n_days': n, 'power': round(pwr, 4)})
        print(f"  diff={eff:>3}%  n={n:>3} days  power={pwr:.3f}")

power_df = pd.DataFrame(records)
power_df.to_csv('step7_cpa_power_grid.csv', index=False)
print("Saved: step7_cpa_power_grid.csv")

# ── 4. Pivot & print formatted table ─────────────────────────────────────────
pivot = power_df.pivot(index='effect_size_pct', columns='n_days', values='power')
pivot.index   = [f"{e}%" for e in pivot.index]
pivot.columns = [f"{n}d" for n in pivot.columns]
print("\n── Power Table (CPA t-test, simulated, n_sim=2000) ──────────────────")
print(f"{'Effect':>8}", end='')
for col in pivot.columns:
    print(f"  {col:>7}", end='')
print()
for idx, row in pivot.iterrows():
    print(f"{idx:>8}", end='')
    for v in row:
        flag = " ✓" if v >= 0.80 else "  "
        print(f"  {v:.3f}{flag[:1]}", end='')
    print()

# ── 5. Power curves plot ──────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 6))
colors  = ['#E53935', '#FB8C00', '#43A047', '#1E88E5']
markers = ['o', 's', '^', 'D']

for (eff, grp), color, marker in zip(power_df.groupby('effect_size_pct'), colors, markers):
    ax.plot(grp['n_days'], grp['power'], marker=marker, color=color,
            linewidth=2, markersize=7, label=f'{eff}% difference')

ax.axhline(0.80, color='black', linestyle='--', linewidth=1.5, label='80% power target')
ax.axvline(90,   color='gray',  linestyle=':',  linewidth=1.2, label='Current data (90 days equiv.)')
ax.set_xlabel('Sample Size (days per channel)', fontsize=12)
ax.set_ylabel('Statistical Power', fontsize=12)
ax.set_title('Power Analysis: CPA Pairwise t-Test\n(base CPA ≈ $12,505, std = 15% of mean)',
             fontsize=13, fontweight='bold')
ax.set_ylim(0, 1.05)
ax.set_xticks(sample_sizes)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('power_analysis_cpa.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: power_analysis_cpa.png")

# ── 6. Minimum days for 80 % power ───────────────────────────────────────────
TARGET  = 0.80
fine_ns = list(range(10, 200, 5))

print("\n── Minimum Days for 80% Power ───────────────────────────────────────")
print(f"{'Effect':>8}  {'Min days':>10}  {'90-day power':>14}  Status")
min_days_records = []
for eff in effect_sizes:
    pwr_at_90 = power_df[(power_df['effect_size_pct'] == eff) &
                         (power_df['n_days'] == 90)]['power'].values[0]
    min_n = None
    for n in fine_ns:
        p = empirical_power_cpa(eff, BASE_CPA, n, n_sim=1000)
        if p >= TARGET:
            min_n = n
            break
    status = "sufficient" if pwr_at_90 >= TARGET else "insufficient"
    min_str = f"{min_n}d" if min_n else ">200d"
    print(f"{eff:>7}%  {min_str:>10}  {pwr_at_90:>13.1%}  {status}")
    min_days_records.append({'effect_size_pct': eff, 'min_days_80pct': min_n,
                              'power_at_90d': round(pwr_at_90, 4), 'sufficient_90d': status})

min_df = pd.DataFrame(min_days_records)
min_df.to_csv('step7_min_days.csv', index=False)
print("Saved: step7_min_days.csv")

# ── 7. Adequacy for Fisher-significant conversion pairs ───────────────────────
# Use n_obs ≈ rows_per_channel × avg_clicks (or use actual aggregated click counts)
agg = (df.groupby('Campaign_Type')
         .agg(Total_Clicks=('Clicks', 'sum'))
         .reset_index())
avg_clicks_per_channel = agg['Total_Clicks'].mean()
N_OBS_BASE = int(avg_clicks_per_channel)

# Map to days: 200k rows / 5 channels / (365/1) ≈ 109 rows/channel/day
ROWS_PER_CHANNEL   = df.shape[0] / 5   # 40,000
ROWS_PER_CHAN_DAY  = ROWS_PER_CHANNEL / 365
CLICKS_PER_CHAN_DAY = agg['Total_Clicks'].mean() / 365

DAYS_EQUIV = 90   # task asks us to assess 90-day adequacy

n_obs_90d = int(CLICKS_PER_CHAN_DAY * DAYS_EQUIV)

print(f"\n── Conversion Adequacy Assessment (90 days ≡ {n_obs_90d:,} clicks/channel) ──")
print(f"{'Pair':<35}  {'Diff(pp)':>9}  {'Power@90d':>10}  {'Min days':>10}  Status")

adequacy_records = []
for _, row in sig_pairs.iterrows():
    diff_abs = abs(row['Rate_A'] - row['Rate_B'])
    pwr      = empirical_power_conv(diff_abs, min(row['Rate_A'], row['Rate_B']),
                                    n_obs_90d, n_sim=1000)
    # Find min days
    min_n_d = None
    for nd in range(1, 400, 2):
        n_obs_nd = int(CLICKS_PER_CHAN_DAY * nd)
        if n_obs_nd < 10:
            continue
        p = empirical_power_conv(diff_abs, min(row['Rate_A'], row['Rate_B']),
                                 n_obs_nd, n_sim=500)
        if p >= TARGET:
            min_n_d = nd
            break
    status = "sufficient" if pwr >= TARGET else "insufficient"
    min_str = f"{min_n_d}d" if min_n_d else ">400d"
    print(f"{row['pair']:<35}  {diff_abs*100:>8.4f}pp  {pwr:>9.1%}  {min_str:>10}  {status}")
    adequacy_records.append({
        'pair': row['pair'], 'diff_pp': round(diff_abs*100, 4),
        'power_at_90d': round(pwr, 4), 'min_days_80pct': min_n_d, 'status': status
    })

adequacy_df = pd.DataFrame(adequacy_records)
adequacy_df.to_csv('step7_conv_adequacy.csv', index=False)
print("Saved: step7_conv_adequacy.csv")

# ── 8. Supplementary heatmap — power grid ────────────────────────────────────
fig2, ax2 = plt.subplots(figsize=(8, 5))
import seaborn as sns

heat_data = power_df.pivot(index='effect_size_pct', columns='n_days', values='power')
heat_data.index   = [f"{e}%" for e in heat_data.index]
heat_data.columns = [f"{n}d"  for n in heat_data.columns]

annot = heat_data.applymap(lambda v: f"{v:.2f}")
sns.heatmap(heat_data, annot=annot, fmt='', cmap='RdYlGn', vmin=0, vmax=1,
            linewidths=0.5, ax=ax2, cbar_kws={'label': 'Power'})
ax2.set_xlabel('Sample Size (days)', fontsize=11)
ax2.set_ylabel('Effect Size', fontsize=11)
ax2.set_title('CPA Power Heatmap\n(green = ≥ 80% power, red = underpowered)',
              fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig('step7_power_heatmap.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: step7_power_heatmap.png")

print("\nAll Step 7 outputs saved successfully.")
