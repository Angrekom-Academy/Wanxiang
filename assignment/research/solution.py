"""Day-ahead normalized power residuals. Each row block is one local day."""
import numpy as np
import lightgbm as lgb

FINAL = "HS"


def state(g):
    # Daily daylight mean, approximately scaled for seasonal solar elevation.
    length = (g > 0).sum(-1).clip(1)
    return np.digitize(g.sum(-1)*48/length**2, [170, 350])


def features(h, f):
    g, t = f
    old, temp, obs, actual, power = h
    smooth = np.convolve(g, np.ones(7)/7, 'same')
    base = g*.0009
    x = dict(ghi=g, temp=t, slot=np.arange(96), smooth=smooth,
             shape=g-smooth, peak=g.max(), mean=g.mean(),
             length=(g>0).sum(), rough=np.abs(np.diff(g)).mean(),
             thermal=t-t.mean(), amplitude=np.ptp(t))
    z = state(obs)
    counts = np.ones((3, 3))
    np.add.at(counts, (z[:-1], z[1:]), 1)
    prior = counts[z[-1]] / counts[z[-1]].sum()
    bias = obs-old
    x.update(Hlast=power[-1], Hmean=power.mean(0), Hstd=power.std(0),
             Hday=power[-1].mean(), Hweek=power.mean(),
             Sprev=z[-1], Snext=state(g), Sstay=prior[z[-1]],
             Slow=prior[0], Shigh=prior[2], Smean=z.mean(),
             Sswitch=(z[1:]!=z[:-1]).mean(), Sdelta=state(g)-z[-1],
             Cday=bias[-1].mean(), Cweek=bias.mean(), Cslot=bias.mean(0),
             Cghi=g+bias.mean(0), Ctemp=t+(actual-temp).mean(0))
    return np.column_stack(np.broadcast_arrays(*x.values())), list(x), base


def arrays(d):
    a = d[['nwp_ghi','nwp_temp','lmd_ghi','lmd_temp','power_mw']].to_numpy(float,copy=True)
    a[:,-1] /= d.capacity_mw.to_numpy()
    return a.T.reshape(5,-1,96)


def train_variants(train, variants):
    rows, targets = [], []
    for _, d in train.groupby('site'):
        a = arrays(d.sort_values('time'))
        for i in range(7,a.shape[1]):
            x,names,b = features(a[:,i-7:i],a[:2,i])
            mask = x[:,0]>0
            rows.append(x[mask])
            targets.append((a[4,i]-b)[mask])
    X, y = np.vstack(rows), np.concatenate(targets)
    models = {}
    for v in variants:
        cols = [j for j,k in enumerate(names) if k[0].islower() or k[0] in v]
        model = lgb.train(dict(objective='regression_l1', num_leaves=12,
            min_data_in_leaf=120, learning_rate=.05, seed=42, num_threads=3,
            deterministic=True, force_col_wise=True, verbosity=-1),
            lgb.Dataset(X[:,cols],label=y), num_boost_round=100)
        models[v] = model, cols
    return models


def fit(train):
    return train_variants(train,[FINAL])[FINAL]


def predict(models, history, forecast):
    model, cols = models
    x,_,b = features(arrays(history),forecast[['nwp_ghi','nwp_temp']].to_numpy().T)
    y = b + model.predict(x[:,cols],num_threads=1)
    return np.where(b>0,y.clip(0,1),0)*forecast.capacity_mw.to_numpy()
