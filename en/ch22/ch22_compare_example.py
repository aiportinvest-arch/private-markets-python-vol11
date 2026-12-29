"""Chapter 22: treat the calculator example as a received offering document
and compare with pension quantiles and an index PME. Inputs: pages.js
(EXAMPLE), data/tools.json (S&P 500 index), data/perf.json."""
import json, math, os, re, sys
from datetime import date
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch22/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
js = (ROOT / "app" / "pages.js").read_text(encoding="utf-8")
m = re.search(r"const EXAMPLE = \{ rows: (\[.*?\]\]), nav: (\d+), "
              r"navDate: \"([\d-]+)\" \}", js)
rows = [(d, float(v)) for d, v in json.loads(m.group(1))]
nav, nav_date = float(m.group(2)), m.group(3)
YR = 31557600000 / 86400000           # xirr in pcommon.js: 1 yr = 365.25 days


def days(d):
    return date.fromisoformat(d).toordinal()


def xirr(fl):                          # same bisection as pcommon.js xirr
    t0 = min(t for t, _ in fl)
    npv = lambda r: sum(v / (1 + r) ** ((t - t0) / YR) for t, v in fl)
    a, b = -0.9999, 20.0
    fa = npv(a)
    for _ in range(200):
        mid = (a + b) / 2
        fm = npv(mid)
        if abs(fm) < 1e-9:
            return mid
        if fa * fm < 0:
            b = mid
        else:
            a, fa = mid, fm
    return (a + b) / 2


paid = -sum(v for _, v in rows if v < 0)
dist = sum(v for _, v in rows if v > 0)
fl = [(days(d), v) for d, v in rows] + [(days(nav_date), nav)]
irr = xirr(fl)
print("1) Example cash flows (made up; negative = call)")
print("  " + ", ".join(f"{d[2:7]} {v:+.0f}" for d, v in rows))
print(f"  Value {nav:.0f} ({nav_date})")
print(f"  Paid {paid:.0f}, dist. {dist:.0f}, TVPI {(dist + nav) / paid:.2f}x,"
      f" DPI {dist / paid:.2f}x, RVPI {nav / paid:.2f}x, IRR {irr * 100:.1f}%")

sp = json.loads((ROOT / "data" / "tools.json").read_text("utf-8"))["sp500"]
T = [days(d) for d in sp["dates"]]
print(f"\n2) Index: {sp['note']}, {sp['dates'][0]} ~ {sp['dates'][-1]},"
      f" {len(T)} quarters")


def idx_sp(t):                         # idxAt in pme(): log-linear interpolation
    i = next(k for k, x in enumerate(T) if x >= t)
    if i == 0:
        return sp["idx"][0]
    f = (t - T[i - 1]) / (T[i] - T[i - 1])
    a, b = math.log(sp["idx"][i - 1]), math.log(sp["idx"][i])
    return math.exp(a + f * (b - a))


def pme(index):
    tend = days(nav_date)
    fv_c = fv_d = 0.0
    g = []
    for d, v in rows:
        f = index(tend) / index(days(d))
        if v < 0:
            fv_c += -v * f
        else:
            fv_d += v * f
        g.append((days(d), v * f))
    return (fv_d + nav) / fv_c, xirr(g + [(tend, nav)]), fv_c, fv_d


ks, da, fc, fd = pme(idx_sp)
print(f"  Index-grown calls {fc:.1f}, dist. {fd:.1f} + value {nav:.0f}"
      f" = {fd + nav:.1f}")
print(f"  KS-PME {ks:.2f}x, Direct Alpha {da * 100:.1f}%")
t_base = days(rows[0][0])
for rate in (4, 8, 10, 11.05, 12):
    fx = lambda t, r=rate: math.exp(math.log(1 + r / 100) * (t - t_base) / YR)
    print(f"  vs fixed {rate:5.2f}% a year: KS-PME {pme(fx)[0]:.2f}x")

perf = json.loads((ROOT / "data" / "perf.json").read_text("utf-8"))
b = next(x for x in perf["src"]["calpers"]["cls"]["buyout"]["by_vintage"]
         if x["b"] == "2019–21")
print(f"\n3) CalPERS buyout vintage {b['b']}, n={b['n']}"
      f" (asof {perf['asof']['calpers']}, 25% / 50% / 75%)")
mine = {"irr": irr * 100, "tvpi": (dist + nav) / paid, "dpi": dist / paid}
for k, v in mine.items():
    q = b[k]
    pos = ("below 25%" if v < q[0] else "25~50%" if v < q[1] else
           "50~75%" if v < q[2] else "above 75%")
    print(f"  {k.upper():4s} ours {v:6.2f}  quart. {q[0]:.2f} / {q[1]:.2f} /"
          f" {q[2]:.2f}  → {pos}")
