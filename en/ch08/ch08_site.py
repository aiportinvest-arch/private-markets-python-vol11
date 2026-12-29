# ch08_site.py - after Chapter 7, pull the venture tab's numbers (Chapter 8)
# back out of the site data: formd, perf, kr and maturity JSON files,
# and check that the stage shares (stage_share) close to 100% each year.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch08/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
fd, perf = J("formd.json"), J("perf.json")
kr, mat = J("kr.json"), J("maturity.json")

# 1) Form D, last 4 quarters: count and average sale (amount ÷ first filings)
avg = {}
for k in ("vc", "pe", "hf"):
    c = fd["cls"][k]; n4, s4 = sum(c["n"][-4:]), sum(c["sold"][-4:])
    avg[k] = s4 / n4 * 1000
    print(f"[Form D {fd['quarters'][-4]}~{fd['asof']}] {k}: {n4:,} filings, "
          f"total {s4:.1f}B, average ${avg[k]:.2f}M")
print(f"  PE ÷ VC average sale = {avg['pe'] / avg['vc']:.1f}x")

# 2) Pension venture: rows n, funds with an IRR n_irr, vintage buckets
for s in ("calpers", "calstrs"):
    st = perf["src"][s]["cls"]["vc"]; mt = st["mature"]
    print(f"[{s} vc] n={st['n']} n_irr={st['n_irr']} IRR={st['irr']}")
    print(f"   DPI={st['dpi']}")
    print(f"   mature n={mt['n']} IRR={mt['irr']}")
    print(f"   mature DPI={mt['dpi']}")
    print("   vintage bucket n:", " ".join(f"{b['b']}:{b['n']}"
                                   for b in st["by_vintage"]))

# 3) Stage shares: yearly total, early share first year -> last year
S = kr["stage_share"]; Y = S["years"]
sums = [round(a + b + c, 1) for a, b, c in zip(S["early"], S["mid"], S["late"])]
print(f"[stage shares {Y[0]}~{Y[-1]}] yearly total",
      f"min {min(sums)}, max {max(sums)}")
for k in ("early", "mid", "late"):
    a = S[k]
    print(f"  {k:5s} {Y[0]} {a[0]:5.1f}% → {Y[-1]} {a[-1]:5.1f}% "
          f"(d = {a[-1] - a[0]:+.1f}pp)")

# 4) Korean venture partnerships and fund-of-funds sub-funds
vt, fof = kr["vt"], kr["fof"]
print(f"[partnerships {vt['asof']}] {vt['n']:,},",
      f"total fund size KRW {sum(vt['amt']):.1f}tn")
yc = zip(vt["years"][-5:], vt["count"][-5:])
print("  last five registration years:", " ".join(f"{y}:{c}" for y, c in yc))
print(f"[FoF sub-funds] {fof['n']:,}, lead managers {fof['gp_n']}")
print("  top 3:", [f"{g} {c}" for g, c in fof["gp_top"][:3]])

# 5) Maturities: the year with most funds and the year with most money
iy = max(range(len(mat["n"])), key=lambda i: mat["n"][i])
ia = max(range(len(mat["amt"])), key=lambda i: mat["amt"][i])
print(f"[maturity {mat['asof']}] of {mat['total']:,} total, with a year "
      f"{sum(mat['n']):,}")
print(f"  most funds {mat['years'][iy]}: {mat['n'][iy]}, "
      f"most money {mat['years'][ia]}: KRW {mat['amt'][ia]:.1f}tn")
print("  maturing 2026-2028:", sum(mat["n"][1:4]))
