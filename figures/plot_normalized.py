"""Rebuild the figure from normalized_replay.py's report with Matplotlib."""
from pathlib import Path
import matplotlib.pyplot as plt

def load(report):
    text = report.read_text(encoding='utf-8')
    rows = text.split('```text')[1].split('```')[0].strip().splitlines()[1:]
    data = {}
    for line in rows:
        label, g, m, count, _ = line.rsplit(None, 4)
        data[label.strip()] = (float(g), float(m))
    return data

def plot(data, destination):
    labels = ['1000 shares','25%','50%','100%','150%','200%','300%']
    colors = ['#006e76','#ad481c']
    ink = '#162e44'
    fig, ax = plt.subplots(figsize=(11,5.7))
    fig.subplots_adjust(left=.10,right=.98,top=.76,bottom=.20)
    fig.text(.035,.90,'How halving usable depth changed the completion gap',size=19,weight='bold',color=ink)
    fig.text(.037,.83,'Change in percentage points, averaged equally over nine dates',size=12,color=ink)
    ax.axvspan(-.60,.60,color='#edf2f7')
    ax.axhline(0,color='#677b88',lw=1.2)
    for j, stock in enumerate(['GOOG','MSFT']):
        x = [i+(j-.5)*.39 for i in range(7)]
        values = [data[k][j] for k in labels]
        ax.bar(x,values,width=.34,color=colors[j],label=stock,zorder=3)
        for xx,v in zip(x,values):
            ax.annotate(f'{v:+.2f}',(xx,v),xytext=(0,5 if v>=0 else -13),textcoords='offset points',ha='center',fontsize=9,weight='bold',color=colors[j])
    ax.set(xlim=(-.60,6.55),ylim=(-25,19),yticks=[-20,-10,0,10],xticks=range(7),xticklabels=['1,000 shares']+labels[1:])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=6,labelsize=11,colors=ink)
    ax.grid(axis='y',color='#dce4ea',linewidth=.6)
    ax.set_axisbelow(True)
    ax.legend(ncol=2,loc='lower right',bbox_to_anchor=(1,1.01),frameon=False,fontsize=11)
    fig.text(.035,.075,'The shaded pair uses a fixed order. Percentages size the order relative to displayed ask depth at arrival.',fontsize=11,color=ink)
    fig.text(.035,.025,'Above zero, the retries lead grew. Below zero, it shrank. Both policies faced the same 10-second deadline.',fontsize=11,color=ink)
    fig.savefig(destination,dpi=200)
    plt.close(fig)

if __name__=='__main__':
    folder = Path(__file__).resolve().parent
    plot(load(folder.parent/'results/normalized/report.md'),folder/'normalized.png')
