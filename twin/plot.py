"""Redraw the figure from the bundled tables."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
TEAL, NAVY, COPPER = '#087768', '#183450', '#b74922'
plt.rcParams.update({'svg.fonttype':'none', 'svg.hashsalt':'research',
                     'font.family':'DejaVu Sans', 'font.size':10,
                     'axes.spines.top':False, 'axes.spines.right':False,
                     'axes.spines.left':False, 'axes.edgecolor':'#cbd5df',
                     'axes.labelcolor':NAVY, 'text.color':NAVY,
                     'xtick.color':NAVY, 'ytick.color':NAVY})

fig,ax=plt.subplots(figsize=(9,3.4))
fig.subplots_adjust(left=.08, right=.975, bottom=.2, top=.78)
ax.axhspan(21,23,color='#e0f2ed')
ax.axvspan(27,39,color='#fae3d4')
for file,label,color in [('ordinary','Ordinary filter',COPPER),('gated','Gated filter',TEAL)]:
    df = pd.read_csv(HERE/(file+'.csv'))
    ax.plot(df.step/2,df.true_C,color=color,lw=2.1,label=label)
ax.set(xlim=(0,72),xticks=range(0,73,6),ylim=(18,23.5),xlabel='Hours from start',ylabel='Zone temperature (°C)')
ax.legend(frameon=False,ncol=2,loc='lower right',bbox_to_anchor=(1,1.015))
ax.set_title("12-hour sensor fault",loc='left',weight='bold',fontsize=14,pad=14)
ax.text(33,22.64,"+2.5 °C",ha='center',color=COPPER,weight='bold')

fig.savefig(HERE/'comparison.svg', metadata={'Date':None})
