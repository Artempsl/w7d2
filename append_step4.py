"""Append Step 4 (t-tests & effect sizes) cells to marketing_lab.ipynb."""
import json
import uuid

NB_PATH = "marketing_lab.ipynb"


def cell_id():
    return uuid.uuid4().hex[:8]


def md(source):
    return {
        "cell_type": "markdown",
        "id": cell_id(),
        "metadata": {},
        "source": source,
    }


def code(source):
    return {
        "cell_type": "code",
        "execution_count": None,
        "id": cell_id(),
        "metadata": {},
        "outputs": [],
        "source": source,
    }


cells = []

# ── Header ──────────────────────────────────────────────────────────────────
cells.append(md("""\
## Step 4 — Statistical Comparisons: Pairwise t-Tests Across Marketing Channels

We compare **5 key metrics** across all **5 marketing channels** using Welch's  
two-sample t-test (unequal variances) and Cohen's *d* effect size.

**Chosen metrics:**

| Metric | Business Rationale |
|---|---|
| CPA | Cost efficiency — how cheaply we acquire a customer |
| ROAS | Revenue return per dollar spent |
| Conversion_Rate | Campaign effectiveness fraction |
| CTR | Audience engagement / ad relevance |
| Engagement_Score | Platform-level audience interaction |

Number of channel pairs: C(5,2) = **10** per metric → **50 total tests**."""))

# ── Imports ──────────────────────────────────────────────────────────────────
cells.append(code("""\
import pandas as pd
import numpy as np
from scipy import stats
from itertools import combinations
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('marketing_data.csv')
print(f"Loaded: {df.shape[0]:,} rows x {df.shape[1]} columns")
print("Channels:", df['Campaign_Type'].unique())"""))

# ── Run t-tests ──────────────────────────────────────────────────────────────
cells.append(code("""\
METRICS = ['CPA', 'ROAS', 'Conversion_Rate', 'CTR', 'Engagement_Score']
CHANNELS = sorted(df['Campaign_Type'].unique())


def cohens_d(a, b):
    pooled = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
    return (a.mean() - b.mean()) / pooled if pooled else 0.0


def effect_label(d):
    ad = abs(d)
    if ad < 0.2:  return 'negligible'
    if ad < 0.5:  return 'small'
    if ad < 0.8:  return 'medium'
    return 'large'


records = []
for metric in METRICS:
    for ch_a, ch_b in combinations(CHANNELS, 2):
        a = df.loc[df['Campaign_Type'] == ch_a, metric].dropna()
        b = df.loc[df['Campaign_Type'] == ch_b, metric].dropna()
        t, p = stats.ttest_ind(a, b, equal_var=False)
        d = cohens_d(a, b)
        records.append({
            'Metric': metric,
            'Channel_A': ch_a,
            'Channel_B': ch_b,
            'Mean_A': round(a.mean(), 6),
            'Mean_B': round(b.mean(), 6),
            'Pct_Diff': round(100 * (a.mean() - b.mean()) / b.mean(), 4),
            't_statistic': round(t, 4),
            'p_value': round(p, 6),
            'Significant': p < 0.05,
            'Cohens_d': round(d, 6),
            'Effect_Size': effect_label(d),
        })

results = pd.DataFrame(records)
print(f"Total comparisons : {len(results)}")
print(f"Significant (p<0.05): {results['Significant'].sum()}  ({results['Significant'].mean()*100:.1f}%)")
print()
print("Significant by metric:")
for m in METRICS:
    sub = results[results['Metric'] == m]
    print(f"  {m:<22}: {sub['Significant'].sum()}/{len(sub)}")
print()
print("Effect size distribution:")
print(results['Effect_Size'].value_counts().to_string())"""))

# ── P-value heatmap ──────────────────────────────────────────────────────────
cells.append(code("""\
fig, axes = plt.subplots(1, len(METRICS), figsize=(22, 6))
fig.suptitle('Pairwise p-values by Metric (Welch\\'s t-test)', fontsize=14, fontweight='bold')

for ax, metric in zip(axes, METRICS):
    sub = results[results['Metric'] == metric]
    matrix = pd.DataFrame(index=CHANNELS, columns=CHANNELS, dtype=float)
    for _, row in sub.iterrows():
        matrix.loc[row['Channel_A'], row['Channel_B']] = row['p_value']
        matrix.loc[row['Channel_B'], row['Channel_A']] = row['p_value']
    np.fill_diagonal(matrix.values.astype(float), 1.0)
    matrix = matrix.astype(float)

    labels = [[f"{matrix.loc[r,c]:.3f}" if not pd.isna(matrix.loc[r,c]) else ""
               for c in CHANNELS] for r in CHANNELS]

    sns.heatmap(matrix, ax=ax, annot=labels, fmt='',
                cmap='RdYlGn', vmin=0, vmax=0.1,
                linewidths=0.5, cbar=ax == axes[-1],
                xticklabels=[c[:3] for c in CHANNELS],
                yticklabels=[c[:3] for c in CHANNELS])
    ax.set_title(metric, fontsize=11)
    ax.tick_params(axis='x', rotation=45)
    ax.tick_params(axis='y', rotation=0)

plt.tight_layout()
plt.savefig('metric_comparison_heatmap.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: metric_comparison_heatmap.png")"""))

# ── Cohen's d heatmap ────────────────────────────────────────────────────────
cells.append(code("""\
fig, axes = plt.subplots(1, len(METRICS), figsize=(22, 6))
fig.suptitle("Cohen's d Effect Size by Metric", fontsize=14, fontweight='bold')

for ax, metric in zip(axes, METRICS):
    sub = results[results['Metric'] == metric]
    matrix = pd.DataFrame(index=CHANNELS, columns=CHANNELS, dtype=float)
    for _, row in sub.iterrows():
        matrix.loc[row['Channel_A'], row['Channel_B']] = row['Cohens_d']
        matrix.loc[row['Channel_B'], row['Channel_A']] = -row['Cohens_d']
    np.fill_diagonal(matrix.values.astype(float), 0.0)
    matrix = matrix.astype(float)

    labels = [[f"{matrix.loc[r,c]:.3f}" if not pd.isna(matrix.loc[r,c]) else ""
               for c in CHANNELS] for r in CHANNELS]

    sns.heatmap(matrix, ax=ax, annot=labels, fmt='',
                cmap='coolwarm', center=0, vmin=-0.05, vmax=0.05,
                linewidths=0.5, cbar=ax == axes[-1],
                xticklabels=[c[:3] for c in CHANNELS],
                yticklabels=[c[:3] for c in CHANNELS])
    ax.set_title(metric, fontsize=11)
    ax.tick_params(axis='x', rotation=45)
    ax.tick_params(axis='y', rotation=0)

plt.tight_layout()
plt.savefig('effect_size_heatmap.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: effect_size_heatmap.png")"""))

# ── Significance summary bar chart ───────────────────────────────────────────
cells.append(code("""\
sig_counts = results.groupby('Metric')['Significant'].sum().reindex(METRICS)
total = results.groupby('Metric')['Significant'].count().reindex(METRICS)

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(METRICS, sig_counts, color='steelblue', edgecolor='white')
ax.axhline(10, color='gray', linestyle='--', linewidth=1, label='Total pairs (10)')
for bar, cnt, tot in zip(bars, sig_counts, total):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.15,
            f'{int(cnt)}/{int(tot)}', ha='center', va='bottom', fontsize=11)
ax.set_ylim(0, 12)
ax.set_xlabel('Metric', fontsize=12)
ax.set_ylabel('# Significant Pairs (p < 0.05)', fontsize=12)
ax.set_title('Significant Pairwise Comparisons per Metric', fontsize=13, fontweight='bold')
ax.legend()
plt.tight_layout()
plt.savefig('step4_significance_summary.png', dpi=150, bbox_inches='tight')
plt.show()
print("Saved: step4_significance_summary.png")"""))

# ── Save CSV & print top results ──────────────────────────────────────────────
cells.append(code("""\
results.to_csv('step4_ttest_results.csv', index=False)
print("Saved: step4_ttest_results.csv")

# Show the 10 comparisons closest to significance
top10 = results.nsmallest(10, 'p_value')[
    ['Metric','Channel_A','Channel_B','Mean_A','Mean_B','Pct_Diff','p_value','Cohens_d','Effect_Size']
]
print()
print("Top 10 comparisons by smallest p-value:")
print(top10.to_string(index=False))"""))

# ── Key Insights ──────────────────────────────────────────────────────────────
cells.append(md("""\
### Step 4 — Key Findings

1. **Zero significant differences**: All 50 pairwise tests returned p > 0.05. No channel  
   pair is statistically distinguishable on any of the five metrics.

2. **Negligible effect sizes**: All Cohen's d values fall below |0.02|, far under the  
   conventional "small" threshold of 0.2. Practical differences are economically  
   meaningless (< 0.4% across all comparisons).

3. **Closest to significance**: CTR — Display vs Email (p ≈ 0.055); Conversion Rate —  
   Email vs Influencer (p ≈ 0.067). Both comfortably above α = 0.05.

4. **Implication**: The data provide **no statistical basis** for preferring one channel  
   over another. This is consistent with a synthetic dataset designed for uniform  
   performance. In a real scenario, multiple-comparison correction (Step 5) would  
   be applied to control family-wise error rate."""))

# ── Write notebook ───────────────────────────────────────────────────────────
nb = json.load(open(NB_PATH, encoding="utf-8"))
before = len(nb["cells"])
nb["cells"].extend(cells)
json.dump(nb, open(NB_PATH, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"Notebook: {before} -> {len(nb['cells'])} cells")
