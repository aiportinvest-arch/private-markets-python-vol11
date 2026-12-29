"""Chapter 15: recompute the hedge-cost screen (pages.js fxhedge) from the rate gap
in data/extra.json and see how much rounding the slider default changes it."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch15/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
E = json.loads((ROOT / "data" / "extra.json").read_text(encoding="utf-8"))
R = E["rates"]
Q, cost = R["quarters"], R["hedge_cost"]
print(f"Rate quarters {Q[0]}~{Q[-1]} ({len(Q)})")

# hedge_cost = US 3-month - Korea 91-day CD (build_extra.py line 32)
bad = [q for q, c, u, k in zip(Q, cost, R["us3m"], R["kr_cd91"])
       if abs(c - (u - k)) > 0.0015]
print(f"Quarters where gap != US 3m - CD 91d: {bad or 'none'}")
print()
print("last 6 quarters  US 3m    CD 91d   gap")
for q, u, k, c in list(zip(Q, R["us3m"], R["kr_cd91"], cost))[-6:]:
    print(f"  {q}     {u:6.3f}   {k:6.3f}  {c:+6.3f}")
neg = [q for q, c in zip(Q, cost) if c < 0]
print(f"Quarters with a negative gap (hedging pays) {len(neg)}: "
      f"{neg[0] if neg else '-'} ~ {neg[-1] if neg else '-'}")
print(f"Highest quarter {Q[cost.index(max(cost))]} {max(cost):.3f}pp")
us = R["us10y"][-1] - R["us2y"][-1]
kr = R["kr10y"][-1] - R["kr3y"][-1]
print(f"Curve slope, same quarter: US 10y-2y {us:+.2f}pp, "
      f"Korea 10y-3y {kr:+.2f}pp")
print()

cur = next(c for c in reversed(cost) if c is not None)
slider = round(cur * 10) / 10          # Math.round(cur * 10) / 10
print(f"Latest gap {cur:.3f}pp -> slider default {slider:.1f}pp")


def hedge(A=1000, H=0.80, Y=3, S=0.009):
    yr = A * H * S
    return yr, yr * Y, H * S


for lab, s in [("slider value", slider), ("data value", cur)]:
    yr, tot, drag = hedge(S=s / 100)
    print(f"  {lab:<12} {s:5.3f}pp: a year {yr:5.2f}, 3y {tot:5.2f}, "
          f"drag {drag:.3%}")
print()
print("Annual cost by hedge ratio (assets 1,000, gap = slider value)")
for H in [0.0, 0.5, 0.8, 1.0]:
    print(f"  {H:4.0%}: {hedge(H=H, S=slider / 100)[0]:5.1f}")
print()
# computed in the screen code but never shown (g = 0.09)
A, Y, g = 1000, 3, 0.09
gross = A * ((1 + g) ** Y - 1)
yr, tot, _ = hedge(S=slider / 100)
print(f"Unused calculation: 3-year gain at 9% {gross:.1f}, "
      f"less hedge cost {gross - tot:.1f} ({tot / gross:.1%} cut)")
