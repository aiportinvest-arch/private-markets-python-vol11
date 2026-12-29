"""Chapter 19: read options.json and maturity.json, summarize by tab
what the options and term screens show, and find hidden blanks."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch19/out/")
    sys.exit(2)
DATA = Path(os.environ["AIPORT_ROOT"]) / "data"
M = json.loads((DATA / "market.json").read_text(encoding="utf-8"))
OP = json.loads((DATA / "options.json").read_text(encoding="utf-8"))
MA = json.loads((DATA / "maturity.json").read_text(encoding="utf-8"))
O = OP["u"]
print("Options as of", OP["asof"], "· underlyings:", len(O))

print("\ntab   names  iv30 max      iv30 range   skew  terms   up")
for tab, u in M["uni"].items():
    names = [k for k in u["tk"] + [u["etf"]] if k in O]   # screen order
    top = max(names, key=lambda k: O[k]["iv30"])
    ivs = [O[k]["iv30"] for k in names]
    sk = sum(O[k]["skew"] is not None for k in names)
    nt = [k for k in names if O[k]["terms"]]
    up = sum(O[k]["terms"][-1][2] > O[k]["terms"][0][2] for k in nt)
    print(f"{tab:6} {len(names):4}  {top:6}{O[top]['iv30']:5.1f}%  "
          f"{min(ivs):5.1f}~{max(ivs):5.1f}%  {sk:3}  {len(nt):4}  {up:3}")

zero = [k for k, o in O.items() if not o["iv30"]]
noterm = [k for k in M["uni"]["credit"]["tk"] + ["BIZD"] if not O[k]["terms"]]
print("\niv30 = 0:", ", ".join(zero))
print(f"Private credit tab list, no per-expiry value: {len(noterm)}")
print("  " + ", ".join(noterm))

o = O["ARCC"]
print(f"\nARCC iv30 {o['iv30']:.1f}%, ATM by expiry (days left: value)")
cells = [f"{d}d: {iv:.2f}%" for _, d, iv in o["terms"]]
print("  " + ", ".join(cells[:3]))
print("  " + ", ".join(cells[3:]))
gaps = [b[1] - a[1] for a, b in zip(o["terms"], o["terms"][1:])]
print("  days between expiries:", gaps)

top = MA["years"][MA["n"].index(max(MA["n"]))]
print(f"\nVC fund maturities: total {MA['total']:,}, bars {sum(MA['n']):,}")
print(f"  busiest year {top} ({max(MA['n'])} funds)")
