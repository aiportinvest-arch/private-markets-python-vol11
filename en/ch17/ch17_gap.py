"""Chapter 17: synthetic data. Small numbers show the time-machine path's
empty quarters and dividends, leaving yourself out, and basket averaging."""
import numpy as np


def path(nav, div):                 # timemachine's path in pages.js (start 0)
    v, out = 100.0, [100.0]
    for i in range(1, len(nav)):
        n0, n1 = nav[i - 1], nav[i]
        if n0 is None or n1 is None or not n0:
            out.append(None)
            continue
        v *= 1 + (n1 - n0 + (div[i] or 0)) / n0
        out.append(round(v, 2))
    return out


nav = [10.0, 10.2, None, 10.6, 10.8]
div = [None] * 5
print("1) empty quarter:", path(nav, div))
print("   real NAV 10.0 → 10.8 = +8.0%, path ends at",
      f"{path(nav, div)[-1] - 100:+.1f}%")

flat = [10.0] * 9
full = [None] + [0.25] * 8
half = [None] + [0.25, None] * 4
print("2) NAV stays 10, dividend 0.25 a quarter:",
      f"\n   all filled {path(flat, full)[-1] - 100:+.1f}%,",
      f"half empty {path(flat, half)[-1] - 100:+.1f}%")

rng = np.random.default_rng(17)
NQ, K = 18, 6
mkt = rng.normal(0.02, 0.06, NQ)
G = np.array([mkt * b + rng.normal(0, 0.06, NQ)
              for b in (0.6, 0.8, 1.0, 1.0, 1.2, 1.4)])


def r2(x, y):
    return np.corrcoef(x, y)[0, 1] ** 2


print("3) 6 names: R² on the others' average vs with self")
for i in range(K):
    oth = np.delete(G, i, axis=0).mean(axis=0)
    print(f"   name {i + 1}: without self {r2(oth, G[i]):.2f}"
          f"  with self {r2(G.mean(axis=0), G[i]):.2f}")

R = np.array([[0.30, -0.20, 0.10, 0.05],
              [-0.10, 0.05, 0.02, 0.03]])          # quarterly returns of two names
paths = np.cumprod(1 + R, axis=1) * 100
hold = paths[:, -1].mean()
reb = np.prod(1 + R.mean(axis=0)) * 100
print(f"4) basket: mean of paths (equal start, left) {hold - 100:+.2f}%")
print(f"   rebalanced to equal weights every quarter {reb - 100:+.2f}%")
