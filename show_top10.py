import pandas as pd
r = pd.read_csv('step4_ttest_results.csv')
print("Columns:", r.columns.tolist())
print(r.nsmallest(10, 'p_value').to_string(index=False))

