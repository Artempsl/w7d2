"""
Step 7 — Power Analysis for CPA differences across marketing channels.

Speed strategy:
  - CPA power  : vectorised numpy simulation (all n_sim at once, no Python loop)
  - Conv power : analytical normal-approximation formula (instantaneous)
"""

import pandas as pd
import numpy as np
from scipy import stats
from scipy.stats import norm
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

RNG    = np.random.default_rng(42)
ALPHA  = 0.05
TARGET = 0.80

# ── 1. Empirical parameters ───────────────────────────────────────────────────
df        = pd.read_csv('marketing_data.csv')
BASE_CPA  = df['CPA'].mean()
STD_CPA   = df['CPA'].std()

conv_df   = pd.read_csv('step6_conv_corrected.csv')
sig_pairs = conv_df[conv_df['significant_fdr']].copy()

agg = df.groupby('Campaign_Type').agg(Total_Clicks=('Clicks','sum')).reset_index()
CLICKS_PER_CHAN_DAY = agg['Total_Clicks'].mean() / 365

print(f"Base CPA            : {BASE_CPA:,.2f}")
print(f"Std  CPA            : {STD_CPA:,.2f}  (CV={STD_CPA/BASE_CPA:.3f})")
print(f"Clicks/channel/day  : {CLICKS_PER_CHAN_DAY:,.0f}")

# ── 2. Vectorised CPA power simulation ───────────────────────────────────────
def empirical_power_cpa(true_diff_pct, base_cpa, n_days, n_sim=2000, alpha=ALPHA):
    """Vectorised Welch t-test power: shape (n_sim, n_days), no Python loop."""
    std    = base_cpa * 0.15
    floor_ = base_cpa * 0.50
    ceil_  = base_cpa * 1.50
    mean_b = base_cpa * (1.0 + true_diff_pct / 100.0)

    a = np.clip(RNG.normal(base_cpa, std, (n_sim, n_days)), floor_, ceil_)
    b = np.clip(RNG.normal(mean_b,   std, (n_sim, n_days)), floor_, ceil_)

    ma, vda = a.mean(1), a.var(1, ddof=1)
    mb, vdb = b.mean(1), b.var(1, ddof=1)
    se      = np.sqrt(vda/n_days + vdb/n_days)
    se      = np.where(se == 0, 1e-12, se)
    t       = (ma - mb) / se
    dfw     = se**4 / ((vda/n_days)**2/(n_days-1) + (vdb/n_days)**2/(n_days-1))
    p_vals  = 2 * stats.t.sf(np.abs(t), df=np.maximum(dfw, 1))
    return float((p_vals < alpha).mean())

# ── 3. Analytical power for two proportions ───────────────────────────────────
def analytical_power_prop(p1, p2, n, alpha=ALPHA):
    """Normal-approximation power for two-proportion z-test (two-sided)."""
    if abs(p1 - p2) < 1e-12:
        return alpha
    z_a   = norm.ppf(1 - alpha/2)
    se_alt = np.sqrt(p1*(1-p1)/n + p2*(1-p2)/n)
    ncp    = abs(p1 - p2) / se_alt
    return float(norm.cdf(ncp - z_a) + norm.cdf(-ncp - z_a))

def min_n_for_power_prop(p1, p2, target=TARGET, alpha=ALPHA):
    """Binary search: minimum n to reach target power."""
    lo, hi = 2, 500_000_000
    for _ in range(60):
        mid = (lo + hi) // 2
        if analytical_power_prop(p1, p2, mid, alpha) >= target:
            hi = mid
        else:
            lo = mid + 1
    return lo if analytical_power_prop(p1, p2, lo, alpha) >= target else None

# ── 4. CPA power grid ─────────────────────────────────────────────────────────
effect_sizes = [5, 10, 15, 20]
sample_sizes = [30, 60, 90, 120, 180]

print("\nCalculating CPA power grid ...")
records = []
for eff in effect_sizes:
    for n in sample_sizes:
        pwr = empirical_power_cpa(eff, BASE_CPA, n)
        records.append({'effect_size_pct': eff, 'n_days': n, 'power': round(pwr, 4)})
        print(f"  diff={eff:>3}%  n={n:>3}d  power={pwr:.3f}")

power_df = pd.DataFrame(records)
power_df.to_csv('step7_cpa_power_grid.csv', index=False)
print("Saved: step7_cpa_power_grid.csv")

# ── 5. Formatted power table ──────────────────────────────────────────────────
pivot = power_df.pivot(index='effect_size_pct', columns='n_days', values='power')
pivot.index   = [f"{e}%" for e in pivot.index]
pivot.columns = [f"{n}d"  for n in pivot.columns]
print("\n── CPA Power Table (n_sim=2000) ─────────────────────────────────────")
header = f"{'Effect':>8}" + "".join(f"  {c:>8}" for c in pivot.columns)
print(header)
for idx, row in pivot.iterrows():
    line = f"{idx:>8}"
    for v in row:
        mark = "+" if v >= TARGET else " "
        line += f"  {v:.3f} {mark}"
    print(line)
print("  (+) = power >= 80%")

# ── 6. Power curves ────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 6))
colors  = ['#E53935', '#FB8C00', '#43A047', '#1E88E5']
markers = ['o', 's', '^', 'D']

for (eff, grp), color, marker in zip(power_df.groupby('effect_size_pct'), colors, markers):
    ax.plot(grp['n_days'], grp['power'], marker=marker, color=color,
            linewidth=2, markersize=7, label=f'{eff}% CPA difference')

ax.axhline(TARGET, color='black', linestyle='--', linewidth=1.5, label='80% power target')
ax.axvline(90,     color='gray',  linestyle=':',  linewidth=1.2, label='90-day reference')
ax.set_xlabel('Sample Size (days per channel)', fontsize=12)
ax.set_ylabel('Statistical Power', fontsize=12)
ax.set_title('Power Analysis: Detecting CPA Differences Between Channels\n'
             '(base CPA ≈ $12,505, simulation std = 15% of mean, Welch t-test)',
             fontsize=12, fontweight='bold')
ax.set_ylim(0, 1.05)
ax.set_xticks(sample_sizes)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('power_analysis_cpa.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: power_analysis_cpa.png")

# ── 7. Minimum days for 80 % power ───────────────────────────────────────────
print("\n── Minimum Days for 80% Power (from grid) ───────────────────────────")
print(f"{'Effect':>8}  {'Min days(grid)':>16}  {'Power@90d':>11}  Status")
min_days_records = []
for eff in effect_sizes:
    pwr90 = power_df.loc[(power_df['effect_size_pct']==eff) &
                          (power_df['n_days']==90), 'power'].values[0]
    sub   = power_df[power_df['effect_size_pct']==eff].sort_values('n_days')
    min_n = next((int(r['n_days']) for _, r in sub.iterrows() if r['power']>=TARGET), None)
    s_str = f"{min_n}d" if min_n else f">{sample_sizes[-1]}d"
    status = "sufficient" if pwr90 >= TARGET else "insufficient"
    print(f"{eff:>7}%  {s_str:>16}  {pwr90:>10.1%}  {status}")
    min_days_records.append({'effect_size_pct': eff,
                              'min_days_in_grid': s_str,
                              'power_at_90d': round(pwr90, 4),
                              'status_90d': status})

min_df = pd.DataFrame(min_days_records)
min_df.to_csv('step7_min_days.csv', index=False)
print("Saved: step7_min_days.csv")

# ── 8. Conversion adequacy (analytical) ──────────────────────────────────────
n_obs_90d = int(CLICKS_PER_CHAN_DAY * 90)
print(f"\n── Conversion Adequacy (90d = {n_obs_90d:,} clicks/channel, analytical) ──")
print(f"{'Pair':<35}  {'Diff(pp)':>9}  {'Power@90d':>10}  {'Min days':>10}  Status")

adequacy_records = []
for _, row in sig_pairs.iterrows():
    p1, p2   = row['Rate_A'], row['Rate_B']
    diff_pp  = abs(p1 - p2) * 100
    pwr90    = analytical_power_prop(p1, p2, n_obs_90d)
    min_obs  = min_n_for_power_prop(p1, p2)
    min_d    = int(np.ceil(min_obs / CLICKS_PER_CHAN_DAY)) if min_obs else None
    min_str  = f"{min_d}d" if min_d else "N/A"
    status   = "sufficient" if pwr90 >= TARGET else "insufficient"
    print(f"{row['pair']:<35}  {diff_pp:>8.4f}pp  {pwr90:>9.1%}  {min_str:>10}  {status}")
    adequacy_records.append({'pair': row['pair'], 'diff_pp': round(diff_pp,4),
                              'power_at_90d': round(pwr90,4),
                              'min_days_80pct': min_d, 'status': status})

pd.DataFrame(adequacy_records).to_csv('step7_conv_adequacy.csv', index=False)
print("Saved: step7_conv_adequacy.csv")

# ── 9. Power heatmap ──────────────────────────────────────────────────────────
fig2, ax2 = plt.subplots(figsize=(8, 5))
heat = power_df.pivot(index='effect_size_pct', columns='n_days', values='power')
heat.index   = [f"{e}%" for e in heat.index]
heat.columns = [f"{n}d"  for n in heat.columns]
sns.heatmap(heat, annot=heat.map(lambda v: f"{v:.2f}"), fmt='',
            cmap='RdYlGn', vmin=0, vmax=1, linewidths=0.5, ax=ax2,
            cbar_kws={'label': 'Power'})
ax2.set_xlabel('Sample Size (days)', fontsize=11)
ax2.set_ylabel('Effect Size', fontsize=11)
ax2.set_title('CPA Power Heatmap  (green >= 80% target)',
              fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig('step7_power_heatmap.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: step7_power_heatmap.png")

print("\nAll Step 7 outputs saved.")
