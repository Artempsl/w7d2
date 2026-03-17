import pandas as pd; df=pd.read_csv('marketing_data.csv'); print(df.columns.tolist()); print(df[['Campaign_Type','Clicks','conversions_est']].head())
