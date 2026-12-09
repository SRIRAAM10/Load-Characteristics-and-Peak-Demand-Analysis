import pandas as pd
import matplotlib.pyplot as plt
FILE="household.csv"
CONNECTED_LOAD=6

# Changing date format to single timestamp
df=pd.read_csv(FILE,sep=";",na_values="?",low_memory=False)
df["ts"]=pd.to_datetime(df["Date"]+ " " +df["Time"],format="%d/%m/%Y %H:%M:%S")
df=df.set_index("ts").drop(columns=["Date","Time"]).astype(float).dropna()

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
    hourly.index.day_of_week>=5,
    hourly.index.hour
]).mean()
weekday,weekend=profile[False],profile[True]
#Demand side managment by load shifting
PEAK_HOURS=range(18,22)
OFFPEAK_HOURS=range(0,6)
SHIFT_FRACTION=0.2
shifted=hourly.copy()
for day,g in hourly.groupby(hourly.index.date):
    pk=g[g.index.hour.isin(PEAK_HOURS)]
    moved=(pk*SHIFT_FRACTION).sum()
    shifted.loc[pk.index]=pk*(1-SHIFT_FRACTION)
    off=g[g.index.hour.isin(OFFPEAK_HOURS)].index
    if len(off) == 6:
        shifted.loc[off] = g.loc[off] + moved / len(off)
    else:
        shifted.loc[pk.index] = pk
new_peak=shifted.max()
#Report
print(f"Period: {hourly.index.min().date()} to {hourly.index.max().date()}")
print(f"Peak demand            : {peak:.2f} kW")
print(f"Average demand         : {avg:.2f} kW")
print(f"Load factor            : {load_factor:.2f}")
print(f"Peak-to-average ratio  : {par:.2f}")
print(f"Demand factor          : {demand_factor:.2f} (connected load assumed {CONNECTED_LOAD} kW)")
print(f"Diversity factor       : {diversity_factor:.2f} (across the 3 sub-meters)")
print(f"Peak after shifting {SHIFT_FRACTION:.0%} of {PEAK_HOURS[0]}-{PEAK_HOURS[-1]+1}h load: "
      f"{new_peak:.2f} kW ({(peak-new_peak)/peak:.1%} reduction)")
#Charts
fig,ax=plt.subplots(1,2,figsize=(12,4))
ax[0].plot(weekday.index,weekday.values,label="Weekday")
ax[0].plot(weekend.index,weekend.values,label="Weekend")
ax[0].set(title="Average daily load curve",xlabel="Hour of day",ylabel="kW")
ax[0].grid()
ax[0].legend()
ax[1].plot(hourly.groupby(hourly.index.hour).mean(),label="Original")
ax[1].plot(shifted.groupby(shifted.index.hour).mean(),label="After load Shifting")
ax[1].set(title="Effect of Loade Shifting",xlabel="Hour of day",ylabel="kW")
ax[1].grid()
ax[1].legend()
plt.tight_layout()
plt.savefig("load_study.png",dpi=150)
print("Chart Saved:load_study.png")


