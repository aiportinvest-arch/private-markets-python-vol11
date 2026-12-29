# ch09_site.py - Chapter 9: recompute the hedge fund tab's structure measures
# from site data: pf.json (Form PF), extra.json (derivatives, domicile), perf.json.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch09/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
pf, ex, perf = J("pf.json"), J("extra.json"), J("perf.json")
Q, T = pf["quarters"], pf["types"]
PFK = ["pe", "vc", "hf", "re", "abs", "oth"]          # PFK in pages.js
last_ = lambda a: next((x for x in reversed(a) if x is not None), None)

hf = T["hf"]
print(f"[Form PF {Q[0]}~{Q[-1]}, {len(Q)} quarters]")
print(f"  hedge funds {hf['n'][-1]:,.0f}, gross {hf['gav'][-1]:,.0f}B, "
      f"net {hf['nav'][-1]:,.0f}B, borrowing {hf['borrow_pct'][-1]*100:.1f}%")

# 1) Borrowing screen sentence (lev.c): last ratios for hedge funds and PE
a, b = last_(hf["borrow_pct"]), last_(T["pe"]["borrow_pct"])
print(f"  lev.c → hedge funds {a*100:.0f}%, private equity {b*100:.0f}%")

# 2) Liquidity bars (drawLg): gross ÷ net, last quarter, largest first
lg = sorted(((k, last_(T[k]["gav"]) / last_(T[k]["nav"])) for k in PFK),
            key=lambda x: -x[1])
print("  gross÷net:", ", ".join(f"{k} {v:.2f}x" for k, v in lg))
i0 = Q.index("2013Q1")
print(f"  hedge funds {Q[i0]} {hf['gav'][i0] / hf['nav'][i0]:.2f}x → "
      f"{Q[-1]} {hf['gav'][-1] / hf['nav'][-1]:.2f}x")

# 3) Top-fund concentration (table 6.3)
for k, v in pf["hf_top_nav_share"].items():
    print(f"  {k:8s} {Q[0]} {v[0]*100:5.1f}% → {Q[-1]} {v[-1]*100:5.1f}%")

# 4) Net asset multiple and annual rate: over 12 years vs. actual quarters
yrs = (len(Q) - 1) / 4
for k in ("hf", "pe"):
    m = T[k]["nav"][-1] / T[k]["nav"][0]
    print(f"  {k} net assets x{m:.2f}, per year (12 yrs)",
          f"{(m**(1/12)-1)*100:.1f}%, per year ({yrs:.2f} yrs)",
          f"{(m**(1/yrs)-1)*100:.1f}%")

# 5) Derivatives (table 5.3, % of net) and Form D domicile (last 4 quarters)
d = ex["deriv_pct"]
print(f"  derivatives/net, hedge funds {d['quarters'][0]} {d['hf'][0]*100:.0f}% → "
      f"{d['quarters'][-1]} {d['hf'][-1]*100:.0f}%,",
      f"private equity {d['pe'][-1]*100:.1f}%")
dm = ex["dom"]["hf"]
qd = ex["dom"]["quarters"]
print(f"  Form D domicile ({qd[0]}~{qd[-1]}, {dm['total']:,} filings):")
print("   ", ", ".join(f"{n} {c / dm['total'] * 100:.1f}%"
                    for n, c in dm["top"][:3]))

# 6) Is there a hedge fund bucket in the performance table?
print("  perf.json type buckets:", list(perf["src"]["calpers"]["cls"]))
