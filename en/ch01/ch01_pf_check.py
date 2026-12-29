"""Chapter 1: recompute the overview and type-comparison numbers from pf/kr.json.
Computed from public data (SEC Form PF statistics, Korean FSC net assets)."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch01/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
pf = json.loads((ROOT / "data" / "pf.json").read_text(encoding="utf-8"))
kr = json.loads((ROOT / "data" / "kr.json").read_text(encoding="utf-8"))
Q, T = pf["quarters"], pf["types"]
last = len(Q) - 1
PFK = ["pe", "vc", "hf", "re", "abs", "oth"]          # same order as pages.js:428
NAME = {"pe": "PE", "vc": "Venture", "hf": "Hedge",
        "re": "RealEst", "abs": "Securit", "oth": "Other"}


def yoy_at(a, i):                                     # pages.js:432
    if i >= 4 and a[i] is not None and a[i - 4]:
        return a[i] / a[i - 4] - 1
    return None


def c3_at(a, i):                                      # c3 at pages.js:485
    return (a[i] / a[i - 12]) ** (1 / 3) - 1 if a[i] and a[i - 12] else None


# 1) total size: first and last quarter
tot = T["tot"]
years = last / 4
print(f"[1] period {Q[0]} - {Q[last]} ({years} years)")
print(f"    net assets {tot['nav'][0]:,.0f} -> {tot['nav'][last]:,.0f} ($bn)"
      f"  x{tot['nav'][last] / tot['nav'][0]:.2f}"
      f"  a year {(tot['nav'][last] / tot['nav'][0]) ** (1 / years) - 1:.1%}")
print(f"    funds {tot['n'][0]:,.0f} -> {tot['n'][last]:,.0f}"
      f"  x{tot['n'][last] / tot['n'][0]:.2f}")
for k, i in (("tot", 0), ("tot", last), ("pe", last)):
    avg = T[k]["nav"][i] * 1000 / T[k]["n"][i]      # $bn -> $ million
    print(f"    avg net assets per fund {k:3s} {Q[i]}: ${avg:.0f}M")

# 2) same arithmetic as the type comparison table (panel 03)
rows = []
for k in PFK:
    a = T[k]["nav"]
    rows.append((k, T[k]["n"][last], a[last], yoy_at(a, last),
                 c3_at(a, last), T[k]["borrow_pct"][last],
                 a[last] - a[last - 4]))
six = sum(r[2] for r in rows)
print(f"\n[2] {Q[last]} types (share base: sum of six {six:,.0f},"
      f" Form PF total {tot['nav'][last]:,.0f})")
print("type      funds netasst share6 sh.tot     1y     3y borrow")
for k, n, nav, y, c3, b, _ in rows:
    print(f"{NAME[k]:7s} {n:7,.0f} {nav:7,.0f} {nav / six:6.1%}"
          f" {nav / tot['nav'][last]:7.1%} {y:+6.1%} {c3:+6.1%} {b:5.1%}")
inc = {r[0]: r[6] for r in rows}
print(f"    1-year increase: PE {inc['pe']:,.0f}, venture {inc['vc']:,.0f}"
      f" -> {inc['pe'] / inc['vc']:.1f}x")

# 3) quarter-by-quarter change of PE net assets: bunched in Q4?
qoq = {1: [], 2: [], 3: [], 4: []}
for i in range(1, last + 1):
    a = T["pe"]["nav"]
    qoq[int(Q[i][-1])].append(a[i] / a[i - 1] - 1)
print("\n[3] PE net assets, change vs previous quarter (mean)")
for qn, v in qoq.items():
    print(f"    Q{qn}: {sum(v) / len(v):+.2%} ({len(v)} observations)")

# 4) Korean share: the PEF line / private-fund total
nav = kr["nav"]["private"]
pef, allp = nav["PEF"][-1], nav["합계"][-1]
print(f"\n[4] Korea {kr['nav']['asof']}: PEF KRW {pef:.2f}tn / private total"
      f" KRW {allp:.1f}tn = {pef / allp:.2%}")
