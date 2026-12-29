"""Chapter 18: synthetic data. How much does a smoothed appraisal value
lower correlation, how much does an 8-quarter correlation swing by chance,
and how corrf's minimum pairs and HHI work. Not real securities."""
import numpy as np

rng = np.random.default_rng(18)


def corrf(a, b):                    # pages.js corrf's pair-count rule
    p = [(x, y) for x, y in zip(a, b)
         if x is not None and y is not None]
    if len(p) < min(8, max(5, int(len(a) * .7))):
        return None
    x, y = np.array(p).T
    return float(np.corrcoef(x, y)[0, 1])


def smooth_ret(r, a):               # appraised value: takes a of market
    v, s = 1.0, [1.0]
    m = np.cumprod(1 + r)
    for x in m:
        v = (1 - a) * v + a * x
        s.append(v)
    s = np.array(s)
    return s[1:] / s[:-1] - 1


NQ = 40
mkt = rng.normal(0.02, 0.08, NQ)
own = 0.9 * mkt + rng.normal(0.0, 0.05, NQ)     # asset moving with market
print("1) Same asset, market vs appraised: correlation with market")
for a in (1.0, 0.5, 0.25):
    s = smooth_ret(own, a)
    c0 = corrf(list(mkt), list(s))
    c1 = corrf(list(mkt[:-1]), list(s[1:]))
    print(f"   pass-through {a:4.2f}: same q {c0:5.2f}, next q {c1:5.2f}")

print("2) true 0.5: range of rolling 8-quarter correlations (40q)")
z = rng.normal(size=(2, NQ))
x, y = z[0], 0.5 * z[0] + np.sqrt(0.75) * z[1]
roll = [corrf(list(x[i - 8:i]), list(y[i - 8:i])) for i in range(8, NQ + 1)]
print(f"   {len(roll)} windows: min {min(roll):.2f}, max {max(roll):.2f},"
      f" full {corrf(list(x), list(y)):.2f}")

print("3) minimum pairs: min(8, max(5, floor(window x 0.7)))")
for W, have in ((20, 6), (20, 8), (8, 5), (8, 4)):
    a = [None] * (W - have) + list(rng.normal(size=have))
    b = list(rng.normal(size=W))
    need = min(8, max(5, int(W * .7)))
    r = corrf(a, b)
    print(f"   window {W:2d}, {have} pairs (need {need}): "
          f"{'blank' if r is None else f'{r:.2f}'}")

w = np.array([40, 25, 15, 10, 10]) / 100
hhi = (w ** 2).sum()
print(f"4) weights 40·25·15·10·10: HHI {hhi:.3f} ({hhi * 1e4:.0f} pts),"
      f"\n   effective number {1 / hhi:.1f}")
