import pandas as pd
import matplotlib.pyplot as plt
FILE="household.csv"
CONNECTED_LOAD=6

# Changing date format to single timestamp
df=pd.read_csv(FILE,sep=";",na_values="?",low_memory=False)
df["ts"]=pd.to_datetime(df["Date"],"",df["Time"],format="%d/%m/%Y %H:%M:%S")
df=df.set_index("ts").drop(columns=["Date","Time"]).astype(float),dropna()

#Changing to Hourly consumption
hourly=df["Global_active_power"].resample("h").mean().dropna()
subs=df[["Sub_metering_1","Sub_metering_2","Sub_metering_3"]].resample("h").mean()*60/1000
#Peak demand
peak=hourly.max()
#Average demand
avg=hourly.mean()
#Load Factor
load_factor=avg/peak
#peak to average ratio
par=peak/avg
#Demand factor
demand_factor=peak/CONNECTED_LOAD
#Diversity factor
diversity_factor=subs.max().sum()/subs.sum(axis=1).max()
#Studying daily load curves
profile=hourly.groupby([
    hourly.index.dayofweek>=5,
    hourly.index.hour
]).mean()
weekday,weekend=profile[False],profile[True]
