"""
Step 6 — Multiple Comparisons Correction
Applies Bonferroni and Benjamini-Hochberg (FDR) corrections to:
  • CPA t-test comparisons      (10 pairs from Step 4)
  • Conversion Rate comparisons (10 pairs from Step 5 Fisher's exact)

Total combined comparisons: 20
"""

import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import warnings
warnings.filterwarnings('ignore')

ALPHA = 0.05

# ── 1. Load existing results ─────────────────────────────────────────────────
ttest  = pd.read_csv('step4_ttest_results.csv')
fisher = pd.read_csv('step5_fisher_results.csv')

# Pull out CPA subset (10 pairs)
cpa = ttest[ttest['metric'] == 'CPA'].copy().reset_index(drop=True)
cpa['pair'] = cpa['group_a'] + ' vs ' + cpa['group_b']

# Rename Fisher columns for consistency
conv = fisher.copy()
conv['pair']    = conv['Channel_A'] + ' vs ' + conv['Channel_B']
conv['group_a'] = conv['Channel_A']
conv['group_b'] = conv['Channel_B']

# ── 2. Multiple comparisons problem summary ──────────────────────────────────
total_cpa  = len(cpa)
total_conv = len(conv)
total_all  = total_cpa + total_conv

exp_fp_cpa  = total_cpa  * ALPHA
exp_fp_conv = total_conv * ALPHA
exp_fp_all  = total_all  * ALPHA

print("══════════════════════════════════════════════════════")
print("  MULTIPLE COMPARISONS PROBLEM — SUMMARY")
print("══════════════════════════════════════════════════════")
print(f"  CPA comparisons (Step 4 t-test) : {total_cpa}")
print(f"  Conversion rate (Step 5 Fisher) : {total_conv}")
print(f"  Total combined comparisons      : {total_all}")
print()
print(f"  At α=0.05, expected false positives by chance alone:")
print(f"    CPA subset       : {exp_fp_cpa:.1f}")
print(f"    Conv. rate subset: {exp_fp_conv:.1f}")
print(f"    Combined total   : {exp_fp_all:.1f}")
print()
print(f"  Uncorrected significant (CPA)  : {cpa['significant'].sum()}")
print(f"  Uncorrected significant (Conv) : {conv['Significant'].sum()}")
print()
print("  ⚠  Any 'significant' result from CPA comparisons is")
print("     potentially a false positive — correction is required.")

# ── 3. Bonferroni correction ─────────────────────────────────────────────────
alpha_bonf_cpa  = ALPHA / total_cpa
alpha_bonf_conv = ALPHA / total_conv

cpa['significant_bonferroni']   = cpa['p_value']  < alpha_bonf_cpa
conv['significant_bonferroni']  = conv['p_value'] < alpha_bonf_conv

print("\n══════════════════════════════════════════════════════")
print("  BONFERRONI CORRECTION")
print("══════════════════════════════════════════════════════")
print(f"  CPA  adjusted α = {ALPHA}/{total_cpa}  = {alpha_bonf_cpa:.6f}")
print(f"  Conv adjusted α = {ALPHA}/{total_conv} = {alpha_bonf_conv:.6f}")
print()
print(f"  Significant after Bonferroni — CPA  : {cpa['significant_bonferroni'].sum()}")
print(f"  Significant after Bonferroni — Conv : {conv['significant_bonferroni'].sum()}")

bonf_conv_sig = conv[conv['significant_bonferroni']]
if len(bonf_conv_sig):
    print("\n  Remaining significant (Conv) after Bonferroni:")
    print(bonf_conv_sig[['pair','Rate_A','Rate_B','p_value']].to_string(index=False))
else:
    print("  No significant pairs remain (Conv) after Bonferroni.")

# ── 4. Benjamini-Hochberg FDR correction ─────────────────────────────────────
cpa_pvals_bh  = stats.false_discovery_control(cpa['p_value'].values,  method='bh')
conv_pvals_bh = stats.false_discovery_control(conv['p_value'].values, method='bh')

cpa['p_value_fdr']  = cpa_pvals_bh
cpa['significant_fdr'] = cpa['p_value_fdr'] < ALPHA

conv['p_value_fdr']    = conv_pvals_bh
conv['significant_fdr'] = conv['p_value_fdr'] < ALPHA

print("\n══════════════════════════════════════════════════════")
print("  BENJAMINI-HOCHBERG FDR CORRECTION")
print("══════════════════════════════════════════════════════")
print(f"  Significant after FDR — CPA  : {cpa['significant_fdr'].sum()}")
print(f"  Significant after FDR — Conv : {conv['significant_fdr'].sum()}")

fdr_conv_sig = conv[conv['significant_fdr']]
if len(fdr_conv_sig):
    print("\n  Remaining significant (Conv) after FDR:")
    print(fdr_conv_sig[['pair','Rate_A','Rate_B','p_value','p_value_fdr']].to_string(index=False))
else:
    print("  No significant pairs remain (Conv) after FDR.")

# ── 5. Comparison summary table ───────────────────────────────────────────────
summary = pd.DataFrame({
    'Dataset':       ['CPA (t-test)', 'Conversion Rate (Fisher)'],
    'N_Comparisons': [total_cpa,      total_conv],
    'Exp_FalsePos':  [exp_fp_cpa,     exp_fp_conv],
    'Uncorrected':   [int(cpa['significant'].sum()),         int(conv['Significant'].sum())],
    'Bonferroni':    [int(cpa['significant_bonferroni'].sum()), int(conv['significant_bonferroni'].sum())],
    'FDR_BH':        [int(cpa['significant_fdr'].sum()),     int(conv['significant_fdr'].sum())],
})

print("\n══════════════════════════════════════════════════════")
print("  CORRECTION METHOD COMPARISON SUMMARY")
print("══════════════════════════════════════════════════════")
print(summary.to_string(index=False))

# ── 6. Save enriched CSVs ─────────────────────────────────────────────────────
cpa.to_csv('step6_cpa_corrected.csv', index=False)
conv.to_csv('step6_conv_corrected.csv', index=False)
summary.to_csv('step6_correction_summary.csv', index=False)
print("\nSaved: step6_cpa_corrected.csv, step6_conv_corrected.csv, step6_correction_summary.csv")

# ── 7. Bar chart — correction method comparison ───────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 6))
fig.suptitle('Effect of Multiple Comparisons Corrections\non Significant Results',
             fontsize=14, fontweight='bold')

methods = ['Uncorrected\n(α=0.05)', 'Bonferroni', 'FDR\n(Benjamini-Hochberg)']
palette = ['#d32f2f', '#F57C00', '#388E3C']

for ax, (label, row) in zip(axes, summary.iterrows()):
    counts = [row['Uncorrected'], row['Bonferroni'], row['FDR_BH']]
    bars   = ax.bar(methods, counts, color=palette, edgecolor='white', width=0.5)
    ax.set_ylim(0, row['N_Comparisons'] + 1)
    ax.axhline(row['Exp_FalsePos'], color='black', linestyle=':', linewidth=1.5,
               label=f"Expected FP by chance: {row['Exp_FalsePos']:.1f}")
    ax.set_title(f"{row['Dataset']}\n(N = {row['N_Comparisons']} comparisons)",
                 fontsize=11)
    ax.set_ylabel('# Significant Comparisons', fontsize=10)
    ax.legend(fontsize=9)
    for bar, cnt in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                str(cnt), ha='center', va='bottom', fontsize=13, fontweight='bold')

plt.tight_layout()
plt.savefig('correction_comparison.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: correction_comparison.png")

# ── 8. P-value trajectory plot (raw vs corrected) ────────────────────────────
fig2, axes2 = plt.subplots(1, 2, figsize=(14, 6))
fig2.suptitle('Raw vs Corrected p-values per Comparison\n(sorted by raw p-value)',
              fontsize=13, fontweight='bold')

datasets = [
    ('CPA t-test', cpa,  'pair', '#1565C0', '#7B1FA2'),
    ('Conversion Rate Fisher', conv, 'pair', '#1B5E20', '#BF360C'),
]

for ax, (title, df, col, c1, c2) in zip(axes2, datasets):
    df_s = df.sort_values('p_value').reset_index(drop=True)
    x    = np.arange(len(df_s))
    ax.plot(x, df_s['p_value'],     'o-', color=c1, label='Raw p-value',    linewidth=1.8, markersize=5)
    ax.plot(x, df_s['p_value_fdr'], 's--', color=c2, label='FDR-adjusted',  linewidth=1.8, markersize=5)
    ax.axhline(ALPHA, color='red',   linestyle='--', linewidth=1.2, label=f'α = {ALPHA}')
    bonf_a = ALPHA / len(df_s)
    ax.axhline(bonf_a, color='orange', linestyle=':', linewidth=1.2,
               label=f'Bonferroni α = {bonf_a:.4f}')
    ax.set_xticks(x)
    ax.set_xticklabels([str(i+1) for i in x], fontsize=9)
    ax.set_xlabel('Comparison (sorted by raw p-value)', fontsize=10)
    ax.set_ylabel('p-value', fontsize=10)
    ax.set_title(title, fontsize=11)
    ax.legend(fontsize=9)

plt.tight_layout()
plt.savefig('step6_pvalue_trajectory.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: step6_pvalue_trajectory.png")
