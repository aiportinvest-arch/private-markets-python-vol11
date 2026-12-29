"""Chapter 16: synthetic data. How much does volatility measured from 18
quarterly changes (std x 2) swing, and how much does a smoothed,
appraisal-based NAV understate it? Not real securities."""
import numpy as np

rng = np.random.default_rng(16)
DAYS_Q, NQ, SIG = 63, 19, 0.30          # 63 days a quarter, 19 quarter ends
n_days = DAYS_Q * (NQ - 1)


def one_path():
    r = rng.normal(0.08 / 252, SIG / np.sqrt(252), n_days)
    px = 100 * np.exp(np.concatenate([[0.0], np.cumsum(r)]))
    return r, px[::DAYS_Q]               # daily returns, 19 quarter-end prices


def qvol(q):                             # same formula as bdcStats
    ch = q[1:] / q[:-1] - 1
    return ch.std(ddof=1) * 2


def smooth(q, a):                        # appraised NAV: passes a of market
    s = [q[0]]
    for v in q[1:]:
        s.append((1 - a) * s[-1] + a * v)
    return np.array(s)


def maxdd(q):
    return (q / np.maximum.accumulate(q) - 1).min()


r, q = one_path()
print(f"true volatility {SIG:.0%}, one path")
print(f"  daily returns x sqrt(252): {r.std(ddof=1) * np.sqrt(252):.1%}")
print(f"  18 quarterly changes x 2 : {qvol(q):.1%}")
for a in (1.0, 0.5, 0.25):
    s = smooth(q, a)
    print(f"  pass-through {a:4.2f}: vol {qvol(s):5.1%}, "
          f"max drawdown {maxdd(s):6.1%}")

est_d, est_q, est_s = [], [], []
for _ in range(2000):
    r, q = one_path()
    est_d.append(r.std(ddof=1) * np.sqrt(252))
    est_q.append(qvol(q))
    est_s.append(qvol(smooth(q, 0.25)))
pc = lambda a: np.percentile(a, [5, 50, 95]) * 100
print("\n2,000 paths, 5th, 50th, 95th percentile of the estimate")
for lab, a in (("daily x √252", est_d), ("quarterly x 2", est_q),
               ("appraisal x 2", est_s)):
    p5, p50, p95 = pc(a)
    print(f"  {lab:<15} {p5:5.1f}% {p50:5.1f}% {p95:5.1f}%")
ratio = np.median(np.array(est_q) / np.array(est_s))
print(f"  market vs appraised volatility (median): {ratio:.1f}x")

# five names with the same risk: chance decides the quarterly-vol ranking
first = np.zeros(5, int)
for _ in range(2000):
    v = [qvol(one_path()[1]) for _ in range(5)]
    first[int(np.argmin(v))] += 1
print("\nSame true volatility, 5 names; times ranked\nlowest volatility:",
      first.tolist())
