"""Run after analyze_liquidity.py --all. Requires matplotlib."""
from pathlib import Path
import csv
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

dates = "20261123 20261124 20261125 20261127 20261130 20261201 20261202 20261203 20261204".split()
stocks = {"GOOG": "#006e76", "MSFT": "#ad481c"}
rows = {}
for day in dates:
    with Path(f"results/liquidity/{day}.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if row["period_utc"] == "session" and int(row["delay_ms"]) == 50:
                rows[day, row["symbol"]] = row
counts = [int(rows[d,"GOOG"]["samples"]) for d in dates]
assert counts == [int(rows[d,"MSFT"]["samples"]) for d in dates]
total = sum(counts)
print("Matched", total, "of", 8*2338+1258, total/(8*2338+1258))
def series(stock, field):
    return [float(rows[d,stock][field]) for d in dates]

# Recover whole snapshot counts from percentages rounded to 0.001 percentage points.
for stock in stocks:
    for field in ["full_fits_pct", "half_fits_pct"]:
        hits = sum(round(n*p/100) for n,p in zip(counts,series(stock,field)))
        print(stock,field,hits,round(100*hits/total,3))
ink = "#172d44"
plt.rcParams.update({"text.color":ink,"axes.labelcolor":ink,"xtick.color":ink,
                     "ytick.color":ink,"font.size":11,"font.family":"DejaVu Sans"})
fig, axes = plt.subplots(2,1,figsize=(11,7.8))
fig.subplots_adjust(left=.105,right=.965,top=.78,bottom=.16,hspace=.54)
fig.text(.035,.93,"How often could the book cover 1,000 shares?",weight="bold",size=22)
fig.text(.037,.882,f"Nasdaq TotalView   /   Top 10 ask levels   /   {total:,} matched windows   /   November–December 2026",size=12)
x = list(range(len(dates)))
for ax,field,title in zip(axes,["median_depth","full_fits_pct"],
                      ["Median displayed ask depth in shares","Share of snapshots with at least 1,000 shares available"]):
    ax.set_title(title,loc="left",pad=12,weight="bold",size=14)
    ax.set_axisbelow(True)
    ax.grid(axis="y",color="#e3e9ef")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0,pad=7)
    ax.set_xlim(-.45,8.45)
    ax.set_xticks(x,[datetime.strptime(d,"%Y%m%d").strftime("%b %d").replace(" 0"," ")+("*" if d=="20261127" else "") for d in dates])
    for k,(stock,color) in enumerate(stocks.items()):
        y = series(stock,field)
        ax.plot(x,y,marker=["o","s"][k],markersize=7,color=color,label=stock,lw=2.5)
        for i,v in enumerate(y):
            label = f"{v:,.0f}" if ax is axes[0] else f"{v:.1f}%"
            ax.annotate(label,(i,v),xytext=(0,10 if k==0 else -18),textcoords="offset points",ha="center",color=color,size=10,weight="bold")
axes[0].set_ylim(0,2000)
axes[0].yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
axes[0].axhline(1000,color="#698095",ls="--",lw=1.3)
axes[1].set_ylim(-15,115)
axes[1].set_yticks([0,25,50,75,100])
axes[1].yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
axes[0].legend(loc="lower right",bbox_to_anchor=(1,1.01),ncol=2,frameon=False)
fig.text(.037,.065,"Sampled 50 ms after each scheduled arrival at full displayed depth. The dashed line marks the order size.",size=10)
fig.text(.037,.035,"* November 27 was an early close. Displayed capacity measures a single snapshot, not completion over 10 seconds.",size=10)
Path("figures").mkdir(exist_ok=True)
fig.savefig("figures/liquidity.png",dpi=190,facecolor="white")
