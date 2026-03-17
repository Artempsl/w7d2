import pandas as pd, numpy as np
df = pd.read_csv('marketing_data.csv')
for col in ['CPA','ROAS','Conversion_Rate','CTR','Engagement_Score']:
    print(f"{col}: mean={df.groupby('Campaign_Type')[col].mean().round(4).to_dict()}")
conv = pd.read_csv('step6_conv_corrected.csv')
print("\nFDR-sig conv pairs:")
print(conv[conv['significant_fdr']][['pair','Rate_A','Rate_B','p_value','p_value_fdr','Odds_Ratio']].to_string())
cpa6 = pd.read_csv('step6_cpa_corrected.csv')
print("\nFDR-sig CPA pairs:")
print(cpa6[cpa6['significant_fdr']][['group_a','group_b','mean_a','mean_b','p_value','cohens_d']].to_string())
pw = pd.read_csv('step7_min_days.csv')
print("\nMin days:", pw.to_string())
adeq = pd.read_csv('step7_conv_adequacy.csv')
print("\nConv adequacy:", adeq.to_string())
