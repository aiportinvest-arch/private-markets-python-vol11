"""Chapter 14: recompute panel 03 of the borrowing view, "Listed BDC leverage
(liabilities ÷ assets)", from data/series.json, and also as liabilities ÷ equity."""
import json
import os
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch14/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
S = json.loads((ROOT / "data" / "series.json").read_text(encoding="utf-8"))
M = json.loads((ROOT / "data" / "mgr.json").read_text(encoding="utf-8"))
Q = S["quarters_fin"]
print(f"{len(S['bdc'])} BDCs, quarters {Q[0]}~{Q[-1]} ({len(Q)}), "
      f"as of {S['asof']}")


def last(a):
    return next((v for v in reversed(a) if v is not None), None)


rows, dropped = [], []
for tk, d in S["bdc"].items():
    navq = sum(v is not None for v in d["nav"])
    if navq < 8:                       # sample condition of bdcStats
        dropped.append((tk, f"{navq} NAV quarters"))
        continue
    li, a = d["liab"][-1], d["assets"][-1]
    if not (li and a):                 # screen rule: both last cells needed
        dropped.append((tk, "no liabilities/assets in the last quarter"))
        continue
    da = last(d["liab"]) / last(d["assets"])
    eq = last(d["eq"])
    rows.append((tk, da, li / (a - li), eq))

rows.sort(key=lambda r: -r[1])
print()
print(" name   liab/asset  liab/(asset-liab)")
for tk, da, de, _ in rows:
    print(f" {tk:<5}  {da:8.1%}   {de:8.1%}")
das = [r[1] for r in rows]
des = [r[2] for r in rows]
print()
print(f"Bars {len(rows)}, dropped {len(dropped)} {dropped}")
print(f"Median liabilities/assets {st.median(das):.1%} "
      f"(high {max(das):.1%}, low {min(das):.1%})")
print(f"Median liabilities/equity, same firms {st.median(des):.1%}")
m = st.median(das)
print(f"Median {m:.1%} converted by formula: {m:.3f}/(1-{m:.3f}) = "
      f"{m / (1 - m):.1%}")

# how well the equity item (eq) matches assets minus liabilities
gap = {tk: abs(eq - (S["bdc"][tk]["assets"][-1]
                     - S["bdc"][tk]["liab"][-1])) / eq
       for tk, _, _, eq in rows if eq}
big = max(gap, key=gap.get)
print(f"Reported equity vs (assets-liabilities): median "
      f"{st.median(gap.values()):.2%}, max {gap[big]:.2%} ({big})")

print()
print("PE tab panel 03: listed manager liab/assets (same date only)")
for r in M["listed"]:
    v = "blank" if r["lev"] is None else f"{r['lev']:.1%}"
    print(f"  {r['t']:<5} {v}")
