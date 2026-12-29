"""Chapter 11: recompute the two denominators of the same "share" (overview
vs private-vs-public) from kr.json, and read the Form PF real estate values."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch11/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
KR = json.loads((ROOT / "data/kr.json").read_text(encoding="utf-8"))
PF = json.loads((ROOT / "data/pf.json").read_text(encoding="utf-8"))
N = KR["nav"]
M, P, PUB = N["months"], N["private"], N["public_total"]
LINES = ["부동산", "특별자산"]

# as pubpriView does: blanks are added as 0 (|| 0)
priv = [sum((P[l][i] or 0) for l in LINES) for i in range(len(M))]
ov = [priv[i] / P["합계"][i] * 100 for i in range(len(M))]
pp = [priv[i] / (priv[i] + PUB[i]) * 100 for i in range(len(M))]
print("as of", N["asof"], "months", len(M), M[0], "~", M[-1])
for i in (0, len(M) - 13, len(M) - 1):
    print(f"{M[i]} real+special {priv[i]:5.1f}tn, private total {P['합계'][i]:5.1f}tn,"
          f" public {PUB[i]:5.1f}tn")
    print(f"        overview way {ov[i]:5.2f}% | private-vs-public way {pp[i]:5.2f}%")
k = max(range(len(M)), key=lambda i: pp[i])
print(f"private-vs-public way, peak {pp[k]:.2f}% ({M[k]})")
nulls = sum(P[l][i] is None for l in LINES for i in range(len(M)))
print("blank months in the two lines:", nulls)
for l in LINES:
    a = P[l]
    print(f"{ {'부동산': 'real estate', '특별자산': 'special assets'}[l]}: latest {a[-1]:.1f}tn, a year ago {a[-13]:.1f}tn,"
          f" 1-year change {(a[-1] / a[-13] - 1) * 100:+.1f}%")

# if one line has a blank month: erase last month's special assets (copy)
sp = list(P["특별자산"])
sp[-1] = None
priv2 = P["부동산"][-1] + (sp[-1] or 0)
print(f"what-if: last month's special assets blank, private-vs-public"
      f" {priv2 / (priv2 + PUB[-1]) * 100:.2f}% (was {pp[-1]:.2f}%)")

# Form PF real estate funds (US)
T, Q = PF["types"]["re"], PF["quarters"]
for i in (-2, -1):
    print(f"Form PF {Q[i]}: {T['n'][i]:,.0f} funds, NAV {T['nav'][i]:,.0f}B,"
          f" GAV {T['gav'][i]:,.0f}B, debt/GAV {T['borrow_pct'][i]:.1%}")
g, n, b = T["gav"][-1], T["nav"][-1], T["borrow_pct"][-1]
print(f"GAV/NAV {g / n:.3f}x, {1 / (1 - b):.3f}x if debt were the only liability,"
      f" non-debt liabilities {(g - n) / g - b:.1%} of GAV")
