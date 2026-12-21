from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from solution import FINAL

out = Path('../../outputs/research')
scores = pd.read_csv(out/'scores.csv',index_col=0)
days = pd.read_csv(out/'cases.csv')
points = pd.read_csv(out/'curves.csv')
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,
                     'axes.edgecolor':'#bccbd0','text.color':'#18314d','font.size':11})
blue,green,red = '#234472','#008679','#cd582e'
fig,(a,b) = plt.subplots(1,2,figsize=(12,4.6),layout='constrained')
for k,c in zip(['naive','ridge',FINAL],[blue,red,green]):
    a.plot(range(6),scores[k][:6],'-o',label=k,color=c,lw=2)
a.set(xticks=range(6),xticklabels=['93','141','189','237','285','333*'],
      xlabel='Training days   (* course split)',ylabel='nMAE (%)')
a.legend(frameon=False)
a.set_title('01   Expanding windows',loc='left',weight='bold')
v = scores.loc['rolling',['F','SC','HC','HS','HSC']]
b.barh(v.index,v-v['F'],color=[green if x<v['F'] else red for x in v])
b.axvline(0,color=blue,lw=1)
b.set_xlabel('Difference from forecast only (percentage points)')
b.set_title('02   Feature sets  /  90 site-days',loc='left',weight='bold')
for i,x in enumerate(v):
    b.text(.98,i,f'{x:.4f}%',transform=b.get_yaxis_transform(),ha='right',va='center',
           bbox=dict(facecolor='white',edgecolor='none',alpha=.9))
fig.savefig(out/'validation.png',dpi=220)
worst = days.loc[(days[FINAL]-days.ridge).idxmax()]
print(worst)
p = points[(points.site==worst.site)&points.time.str.startswith(worst.date)]
fig,a = plt.subplots(figsize=(9,4),layout='constrained')
for k,c in zip(['truth','ridge',FINAL],[blue,red,green]):
    a.plot(np.arange(96)/4,p[k],label=k,color=c,lw=2)
a.fill_between(np.arange(96)/4,p.truth,p[FINAL],color=green,alpha=.15)
a.set(xlabel='Local hour',ylabel='MW',xticks=range(0,25,3))
a.set_title(f'Largest loss relative to ridge   /   {worst.site}   {worst.date}',loc='left',weight='bold')
a.legend(frameon=False)
fig.savefig(out/'failure.png',dpi=220)
