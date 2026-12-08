import pandas as pd
df=pd.read_csv("household_power_consumption.txt",sep=",")
# print(df)
df.to_csv("household.csv",index=False)