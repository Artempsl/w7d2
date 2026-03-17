import pandas as pd
import numpy as np
df = pd.read_csv('marketing_data.csv')
print("CPA stats by channel:")
print(df.groupby('Campaign_Type')['CPA'].agg(['mean','std','min','max']).round(2))
print("\nDuration_Days stats:")
print(df['Duration_Days'].describe())
print("\nUnique durations:", sorted(df['Duration_Days'].unique())[:15])
print("\nDate range:", df['Date'].min(), "to", df['Date'].max())
print("\nConversion rate Fisher significant pairs from step6:")
conv = pd.read_csv('step6_conv_corrected.csv')
sig = conv[conv['significant_fdr']]
print(sig[['pair','Rate_A','Rate_B','Pct_Diff']].to_string(index=False))
