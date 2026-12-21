import numpy as np
import solution
from run import load

data = load('train.csv')
cut = data.time.min() + __import__('pandas').Timedelta(days=333)
m = solution.fit(data[data.time<cut])
before = m[0].model_to_string()
samples = []
for _,d in data[data.time>=cut].groupby('site'):
    for k in range(0,len(d),768):
        samples.append((d.iloc[k:k+672],d.iloc[k+672:k+768,:5]))
def check(pair):
    h,f = pair
    p = solution.predict(m,h.copy(),f.copy())
    assert p.shape==(96,) and np.isfinite(p).all()
    assert ((p>=0)&(p<=f.capacity_mw.to_numpy())).all()
    return p
results = list(map(check,samples))
for pair,p in reversed(list(zip(samples,results))):
    np.testing.assert_array_equal(check(pair),p)
assert before==m[0].model_to_string()
print('PASS: 12 cases, reverse order, bounds, finite shape, unchanged trees')
