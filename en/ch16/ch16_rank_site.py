"""Chapter 16: port the ranking screen's bdcStats (rankView) to Python
and run it on the PE tab (price index) and credit tab (BDC NAV/share)."""
import json
import os
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the files in ch16/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
load = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
M, S = load("market.json"), load("series.json")
Q = S["quarters_fin"]


def ok(v):
    return v is not None


def bdc_stats(src, cut=10**9, loose=False):
    out = []
    for tk, nav in src.items():
        idx = [i for i, v in enumerate(nav) if ok(v) and i <= cut]
        if len(idx) < (5 if loose else 8):
            continue
        navs = [nav[i] for i in idx]
        pk, dd = float("-inf"), []
        for v in navs:
            pk = max(pk, v)
            dd.append(v / pk - 1)
        ch = [navs[k] / navs[k - 1] - 1 for k in range(1, len(idx))
              if idx[k] == idx[k - 1] + 1]
        n = idx[-1] - idx[0]
        cagr = (navs[-1] / navs[0]) ** (4 / n) - 1 if n > 0 else None
        vol = st.stdev(ch) * 2 if len(ch) >= (4 if loose else 6) else None
        out.append(dict(tk=tk, cagr=cagr, vol=vol, maxdd=min(dd),
                        curdd=dd[-1], n=len(idx)))
    return out


def ratio(b):
    return b["cagr"] / b["vol"] if b["vol"] else None


ccy = lambda tk: M["ccy"].get(tk) or "USD"      # same as ccyOf in pages.js
pe = {tk: M["qidx"][tk] for tk in M["uni"]["pe"]["tk"]}
B = sorted(bdc_stats(pe), key=lambda b: -b["cagr"])
print(f"PE tab: {len(B)} names, {Q[0]}-{Q[-1]} quarter-end price index")
print(" No.  Ticker     Ccy     CAGR     Vol    MaxDD  Ratio")
for r, b in enumerate(B, 1):
    print(f" {r:3d}  {b['tk']:<10} {ccy(b['tk']):<4}"
          f" {b['cagr']*100:+6.1f}% {b['vol']*100:6.1f}%"
          f" {b['maxdd']*100:7.1f}%  {ratio(b):5.2f}")
for k in ("cagr", "vol", "maxdd"):
    v = [b[k] * 100 for b in B]
    print(f" {k:<6} range {min(v):6.1f}% to {max(v):6.1f}%")
top = sorted(B, key=lambda b: -ratio(b))[:3]
print(" Top 3 by ratio:", ", ".join(f"{b['tk']} {ratio(b):.2f}" for b in top))

# first replay frame (off = 8 -> 2024Q1) is recomputed with loose criteria
for c in (8, 12):
    E = sorted(bdc_stats(pe, c, True), key=lambda b: -b["cagr"])
    gone = sorted(set(pe) - {b["tk"] for b in E})
    print(f"\n{Q[c]} ranking (loose): {len(E)} names, dropped {gone}")
    print("  Top 3:", ", ".join(f"{b['tk']} {b['cagr']*100:+.1f}%"
                                for b in E[:3]))

# first three names of the overlay view (cmpView): quarterly-change correlation
g = {t: [b / a - 1 if a and b else None for a, b in zip(v, v[1:])]
     for t, v in pe.items()}
for a, b in (("KKR", "BX"), ("KKR", "APO"), ("BX", "APO")):
    p = [(x, y) for x, y in zip(g[a], g[b]) if ok(x) and ok(y)]
    r = st.correlation([x for x, _ in p], [y for _, y in p])
    print(f"{a}-{b} correlation {r:.2f} (n={len(p)})")

# the two debt measures on the profile card: mgr.json and dart.json
r = next(x for x in load("mgr.json")["listed"] if x["t"] == "KKR")
a, li, eq = (r[k]["v"] / 1e9 for k in ("assets", "liab", "equity"))
de = load("dart.json")["corps"]["KKR"]["de"][-1]
print(f"KKR liab/assets {li / a:.0%}, liab/equity {li / eq:.2f}x (card {de:.2f}x),"
      f"\nneither of the two {(a - li - eq) / a:.0%}")

# net-investment-income ranking (bdcRaceView): NII / total assets, annualized
ni = {t: d["nii"][-1] * 4 / d["assets"][-1] * 100
      for t, d in S["bdc"].items() if ok(d["nii"][-1]) and d["assets"][-1]}
top = sorted(ni.items(), key=lambda x: -x[1])
print(f"\n{Q[-1]} NII / total assets (annualized): {len(ni)} BDCs")
print("  Top 3", ", ".join(f"{t} {v:.1f}%" for t, v in top[:3]),
      f"\n  last {top[-1][0]} {top[-1][1]:.1f}%")

# credit tab: NAV per share and the quarter-end price index of the same 20
nav = {tk: d["nav"] for tk, d in S["bdc"].items()}
px = {tk: M["qidx"][tk] for tk in nav}
vn = [b["vol"] for b in bdc_stats(nav)]
vp = [b["vol"] for b in bdc_stats(px)]
mn, mp = st.median(vn) * 100, st.median(vp) * 100
print(f"\n{len(vn)} BDCs, median volatility: NAV/share {mn:.1f}%,"
      f"\n  price index {mp:.1f}% (ratio {mp / mn:.1f})")
dn = [b["maxdd"] for b in bdc_stats(nav)]
dp = [b["maxdd"] for b in bdc_stats(px)]
print(f"Median max drawdown: NAV/share {st.median(dn)*100:.1f}%,"
      f"\n  price index {st.median(dp)*100:.1f}%")
