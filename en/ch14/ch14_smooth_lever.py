"""Chapter 14: turn one made-up asset path into (1) a net asset value smoothed
by marks and (2) a borrowed one, then compare typeRisk and tail measures.
All data are synthetic (fixed seed). Uses numpy."""
import numpy as np

rng = np.random.default_rng(14)
N = 52                                   # same number of quarters as Form PF
r = rng.normal(0.02, 0.06, N - 1)        # made-up quarterly asset returns
r[30:33] = [-0.12, -0.08, -0.05]         # plant one sharp fall


def path(rets, start=100.0):
    return start * np.concatenate([[1.0], np.cumprod(1 + rets)])


def smooth(rets, a=0.25):
    """Marks lag the market: this mark = a*market + (1-a)*last mark."""
    out, prev = [], 0.0
    for x in rets:
        prev = a * x + (1 - a) * prev
        out.append(prev)
    return np.array(out)


def lever(rets, L, cost=0.01):
    """Reset gross/net = L every quarter (borrowing cost per quarter)."""
    return L * rets - (L - 1) * cost


def quant(a, p):                          # same formula as pages.js line 621
    s = np.sort(a)
    k = (len(s) - 1) * p
    f = int(np.floor(k))
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def type_risk(nav):                       # same measures as pages.js line 639
    g = nav[1:] / nav[:-1] - 1
    dd = nav / np.maximum.accumulate(nav) - 1
    return dict(vol=g.std(ddof=1) * 2, worst=g.min(), dd=dd.min(),
                neg=(g < 0).mean(), p5=quant(g, 0.05))


cases = {
    "Assets as is": r,
    "Smoothed by marks": smooth(r),
    "Borrowing 1.10x": lever(r, 1.10),
    "Borrowing 2.41x": lever(r, 2.41),
    "Borrowing 2.78x": lever(r, 2.78),
}
print("path                  vol   worst    max dd  down  low 5%")
for name, g in cases.items():
    k = type_risk(path(g))
    print(f"{name:<18} {k['vol']:6.1%} {k['worst']:7.1%} {k['dd']:7.1%}"
          f" {k['neg']:5.0%} {k['p5']:7.1%}")

g = smooth(r)
print()
print("quant equals numpy.quantile(linear):",
      all(abs(quant(g, p) - np.quantile(g, p)) < 1e-12
          for p in (0.05, 0.25, 0.5, 0.75)))
print("Lag-1 autocorrelation  assets as is "
      f"{np.corrcoef(r[1:], r[:-1])[0, 1]:+.2f}, smoothed "
      f"{np.corrcoef(g[1:], g[:-1])[0, 1]:+.2f}")
