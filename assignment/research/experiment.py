from pathlib import Path
import numpy as np
import pandas as pd
import solution as s
import baseline
from run import load

out = Path('../../outputs/research')
out.mkdir(parents=True,exist_ok=True)
data = load('train.csv')
stats, cases, curves = [], [], []
for site,d in data.groupby('site'):
    assert d.time.diff().dropna().eq(pd.Timedelta(minutes=15)).all()
    g,_,obs,_,p = s.arrays(d)
    z = s.state(obs)
    daily = pd.Series(p.mean(1))
    stats.append(dict(site=site,mean=p.mean(),zero=(p==0).mean(),q95=np.quantile(p,.95),
        lag96=pd.Series(p.ravel()).autocorr(96),day1=daily.autocorr(),
        day7=daily.autocorr(7),stay=(z[1:]==z[:-1]).mean(),
        low=(z==0).mean(),high=(z==2).mean(),bias=(obs-g).mean(),
        dark_miss=((g==0)&(p>0)).sum()))
    pd.crosstab(z[:-1],z[1:],normalize='index').to_csv(out/f'transition_{site}.csv')
pd.DataFrame(stats).to_csv(out/'stats.csv',index=False)
variants = ['F','SC','HC','HS','HSC']
for cut in [93,141,189,237,285,333]:
    start = data.time.min()+pd.Timedelta(days=cut)
    train = data[data.time<start]
    ridge = baseline.fit(train)
    models = s.train_variants(train, variants)
    for site,d in data.groupby('site'):
        for i in range(cut,365 if cut==333 else cut+48,8):
            h = d.iloc[i*96:(i+7)*96]
            y = d.iloc[(i+7)*96:(i+8)*96]
            f = y.iloc[:,:5]
            preds = dict(naive=h.power_mw.to_numpy()[-96:],ridge=baseline.predict(ridge,h,f))
            preds.update({v:s.predict(m,h,f) for v,m in models.items()})
            truth = y.power_mw.to_numpy()
            cap = y.capacity_mw.iloc[0]
            errors = {k:100*np.abs(a-truth).mean()/cap for k,a in preds.items()}
            cases.append(dict(cut=cut,site=site,date=f.time.iloc[0].date(),
                bias=(y.lmd_ghi-y.nwp_ghi).mean(),**errors))
            curves.append(pd.DataFrame(dict(site=site,time=f.time.to_numpy(),truth=truth,**preds)))
    print(cut,flush=True)
df = pd.DataFrame(cases)
df.to_csv(out/'cases.csv',index=False)
pd.concat(curves).to_csv(out/'curves.csv',index=False)
dev = df[df.cut<333]
metrics = list(errors)
table = pd.concat([df.groupby('cut')[metrics].mean(),dev.groupby('site')[metrics].mean(),
                   dev[metrics].mean().to_frame('rolling').T])
table.to_csv(out/'scores.csv')
print(table.round(4).to_string())
