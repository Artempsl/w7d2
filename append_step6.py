"""Append Step 6 (Multiple Comparisons Correction) cells to marketing_lab.ipynb."""
import json
import uuid

NB_PATH = "marketing_lab.ipynb"
ALPHA   = 0.05


def cell_id():
    return uuid.uuid4().hex[:8]


def md(source):
    return {"cell_type": "markdown", "id": cell_id(), "metadata": {}, "source": source}


def code(source):
    return {"cell_type": "code", "execution_count": None, "id": cell_id(),
            "metadata": {}, "outputs": [], "source": source}


cells = []

# ── Header ────────────────────────────────────────────────────────────────────
cells.append(md("""\
## Step 6 — Multiple Comparisons Correction

When conducting many hypothesis tests simultaneously, the probability of at least  
one false positive increases. We apply two standard corrections:

| Method | Logic | Conservatism |
|---|---|---|
| **Bonferroni** | Divide α by number of tests; reject only if p < α/n | Very conservative — controls family-wise error rate (FWER) |
| **Benjamini-Hochberg (FDR)** | Rank p-values; allow a controlled proportion of false discoveries | Less conservative — controls false discovery rate |

**Datasets corrected:**
- CPA pairwise t-tests (Step 4) — 10 comparisons
- Conversion rate Fisher's exact tests (Step 5) — 10 comparisons"""))

# ── Load & problem summary ───────────────────────────────────────────────────
cells.append(code("""\
import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

ALPHA = 0.05

ttest  = pd.read_csv('step4_ttest_results.csv')
fisher = pd.read_csv('step5_fisher_results.csv')

cpa  = ttest[ttest['metric'] == 'CPA'].copy().reset_index(drop=True)
cpa['pair'] = cpa['group_a'] + ' vs ' + cpa['group_b']

conv = fisher.copy()
conv['pair']    = conv['Channel_A'] + ' vs ' + conv['Channel_B']
conv['group_a'] = conv['Channel_A']
conv['group_b'] = conv['Channel_B']

total_cpa, total_conv = len(cpa), len(conv)
total_all = total_cpa + total_conv

print("═"*54)
print("  MULTIPLE COMPARISONS PROBLEM")
print("═"*54)
print(f"  CPA t-test comparisons      : {total_cpa}")
print(f"  Conversion rate comparisons : {total_conv}")
print(f"  Total                        : {total_all}")
print()
print(f"  Expected false positives at α=0.05:")
print(f"    CPA  : {total_cpa*ALPHA:.1f}")
print(f"    Conv : {total_conv*ALPHA:.1f}")
print(f"    Total: {total_all*ALPHA:.1f}")
print()
print(f"  Uncorrected significant — CPA  : {cpa['significant'].sum()}")
print(f"  Uncorrected significant — Conv : {conv['Significant'].sum()}")"""))

# ── Bonferroni ────────────────────────────────────────────────────────────────
cells.append(code("""\
alpha_bonf_cpa  = ALPHA / total_cpa
alpha_bonf_conv = ALPHA / total_conv

cpa['significant_bonferroni']  = cpa['p_value']  < alpha_bonf_cpa
conv['significant_bonferroni'] = conv['p_value'] < alpha_bonf_conv

print(f"Bonferroni α (CPA)  : {ALPHA}/{total_cpa} = {alpha_bonf_cpa:.6f}")
print(f"Bonferroni α (Conv) : {ALPHA}/{total_conv} = {alpha_bonf_conv:.6f}")
print()
print(f"Significant after Bonferroni — CPA  : {cpa['significant_bonferroni'].sum()}")
print(f"Significant after Bonferroni — Conv : {conv['significant_bonferroni'].sum()}")

sig_b = conv[conv['significant_bonferroni']]
if len(sig_b):
    print()
    print("Remaining Conv pairs after Bonferroni:")
    print(sig_b[['pair','Rate_A','Rate_B','p_value']].to_string(index=False))"""))

# ── BH FDR ───────────────────────────────────────────────────────────────────
cells.append(code("""\
cpa['p_value_fdr']  = stats.false_discovery_control(cpa['p_value'].values,  method='bh')
conv['p_value_fdr'] = stats.false_discovery_control(conv['p_value'].values, method='bh')
cpa['significant_fdr']  = cpa['p_value_fdr']  < ALPHA
conv['significant_fdr'] = conv['p_value_fdr'] < ALPHA

print(f"Significant after FDR — CPA  : {cpa['significant_fdr'].sum()}")
print(f"Significant after FDR — Conv : {conv['significant_fdr'].sum()}")

sig_f = conv[conv['significant_fdr']]
if len(sig_f):
    print()
    print("Remaining Conv pairs after FDR:")
    print(sig_f[['pair','Rate_A','Rate_B','p_value','p_value_fdr']].to_string(index=False))"""))

# ── Summary table ──────────────────────────────────────────────────────────────
cells.append(code("""\
summary = pd.DataFrame({
    'Dataset':       ['CPA (t-test)', 'Conversion Rate (Fisher)'],
    'N':             [total_cpa, total_conv],
    'Exp_FP':        [total_cpa*ALPHA, total_conv*ALPHA],
    'Uncorrected':   [int(cpa['significant'].sum()),               int(conv['Significant'].sum())],
    'Bonferroni':    [int(cpa['significant_bonferroni'].sum()),    int(conv['significant_bonferroni'].sum())],
    'FDR_BH':        [int(cpa['significant_fdr'].sum()),           int(conv['significant_fdr'].sum())],
})
print("Correction Method Comparison:")
print(summary.to_string(index=False))

summary.to_csv('step6_correction_summary.csv', index=False)
cpa.to_csv('step6_cpa_corrected.csv', index=False)
conv.to_csv('step6_conv_corrected.csv', index=False)"""))

# ── Bar chart ──────────────────────────────────────────────────────────────────
cells.append(code("""\
fig, axes = plt.subplots(1, 2, figsize=(13, 6))
fig.suptitle('Effect of Multiple Comparisons Corrections on Significant Results',
             fontsize=13, fontweight='bold')

methods = ['Uncorrected\\n(α=0.05)', 'Bonferroni', 'FDR\\n(BH)']
palette = ['#d32f2f', '#F57C00', '#388E3C']

for ax, (_, row) in zip(axes, summary.iterrows()):
    counts = [row['Uncorrected'], row['Bonferroni'], row['FDR_BH']]
    bars   = ax.bar(methods, counts, color=palette, edgecolor='white', width=0.5)
    ax.axhline(row['Exp_FP'], color='black', linestyle=':', linewidth=1.5,
               label=f"Expected FP: {row['Exp_FP']:.1f}")
    ax.set_ylim(0, row['N'] + 1)
    ax.set_title(f"{row['Dataset']}\\n(N = {row['N']} comparisons)", fontsize=11)
    ax.set_ylabel('# Significant Comparisons', fontsize=10)
    ax.legend(fontsize=9)
    for bar, cnt in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                str(cnt), ha='center', va='bottom', fontsize=13, fontweight='bold')

plt.tight_layout()
plt.savefig('correction_comparison.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: correction_comparison.png")"""))

# ── p-value trajectory ────────────────────────────────────────────────────────
cells.append(code("""\
fig2, axes2 = plt.subplots(1, 2, figsize=(14, 6))
fig2.suptitle('Raw vs Corrected p-values (sorted by raw p-value)',
              fontsize=13, fontweight='bold')

datasets = [
    ('CPA t-test', cpa,  '#1565C0', '#7B1FA2'),
    ('Conversion Rate Fisher', conv, '#1B5E20', '#BF360C'),
]

for ax, (title, df, c1, c2) in zip(axes2, datasets):
    d = df.sort_values('p_value').reset_index(drop=True)
    x = np.arange(len(d))
    ax.plot(x, d['p_value'],     'o-',  color=c1, label='Raw p-value',   lw=1.8, ms=5)
    ax.plot(x, d['p_value_fdr'], 's--', color=c2, label='FDR-adjusted',  lw=1.8, ms=5)
    ax.axhline(ALPHA,         color='red',    linestyle='--', lw=1.2, label=f'α = {ALPHA}')
    ax.axhline(ALPHA/len(d),  color='orange', linestyle=':',  lw=1.2,
               label=f'Bonferroni α = {ALPHA/len(d):.4f}')
    ax.set_xticks(x); ax.set_xticklabels([str(i+1) for i in x], fontsize=9)
    ax.set_xlabel('Comparison # (sorted by raw p)', fontsize=10)
    ax.set_ylabel('p-value', fontsize=10)
    ax.set_title(title, fontsize=11)
    ax.legend(fontsize=9)

plt.tight_layout()
plt.savefig('step6_pvalue_trajectory.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: step6_pvalue_trajectory.png")"""))

# ── Key findings ──────────────────────────────────────────────────────────────
cells.append(md("""\
### Step 6 — Key Findings

1. **CPA (t-test)**: 0 significant before correction → 0 after both corrections.  
   No false positives possible; all CPA p-values are far above α/n.

2. **Conversion rate (Fisher's)**: 7 significant before and after both corrections.  
   All 7 pairs have p < 0.001, well below Bonferroni threshold of 0.005.  
   FDR adjustment raises p-values slightly but does not change the decision.

3. **No false positives were uncovered**: The 7 Fisher's significant results are  
   genuine (though practically trivial) — corrections confirm rather than overturn them.

4. **Practical implication**: Even the strictest correction (Bonferroni) keeps the  
   same 7 pairs significant. The max effect size remains OR ≈ 1.008. Statistical  
   robustness is confirmed, but the business recommendation is unchanged:  
   differences are too small to act on."""))

# ── Write notebook ─────────────────────────────────────────────────────────────
nb = json.load(open(NB_PATH, encoding="utf-8"))
before = len(nb["cells"])
nb["cells"].extend(cells)
json.dump(nb, open(NB_PATH, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"Notebook: {before} -> {len(nb['cells'])} cells")
