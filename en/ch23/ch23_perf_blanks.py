"""Chapter 23: check the reasons written in the blank-cell tables against the data:
(1) blank cells in the performance table and why, (2) sample sizes, (3) missing
series and types, (4) survivor counts by year. Inputs: AIPORT_ROOT/data/*.json."""
import json, os, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch23/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda n: json.loads((ROOT / "data" / f"{n}.json").read_text("utf-8"))
perf, tools, pf, kr = J("perf"), J("tools"), J("pf"), J("kr")
CLS = ["buyout", "growth", "vc", "credit", "real", "sec"]
MIN = perf["min_n"]

print(f"1) Cells: 2 pensions × {len(CLS)} types × vintage buckets"
      f" {len(perf['buckets'])} = {2 * len(CLS) * len(perf['buckets'])} cells")
print(f"  Minimum sample for quantiles: {MIN} (MINN in pipeline/build_data.py)")
why = Counter()
blank = {k: 0 for k in ("irr", "tvpi", "dpi")}
for s, d in perf["src"].items():
    for c in CLS:
        for b in d["cls"][c]["by_vintage"]:
            for k in blank:
                blank[k] += b[k] is None
            if b["irr"] is None:
                why["fund count < 5" if b["n"] < MIN else "has funds, few IRR values"] += 1
                if b["n"] >= MIN:
                    print(f"  {s} {c} {b['b']}: n={b['n']}, IRR blank,"
                          f" TVPI {b['tvpi']}")
al = perf["src"]["calpers"]["cls"]["all"]["by_vintage"][-1]
print(f"  (note) calpers whole program {al['b']}: n={al['n']}, IRR {al['irr']}")
print("  Blank cells:", blank)
print("  Why IRR is blank:", dict(why))
for s, d in perf["src"].items():
    full = [c for c in CLS if all(b["irr"] for b in d["cls"][c]["by_vintage"])]
    none = [c for c in CLS
            if not any(b["irr"] for b in d["cls"][c]["by_vintage"])]
    print(f"  {s}: types with all six buckets {full or 'none'},"
          f" types with none {none}")

print("\n2) Sample sizes in the reason text, checked in the data")
for c, said in (("sec", "4 to 8"), ("real", "about ten")):
    n = {s: d["cls"][c]["n"] for s, d in perf["src"].items()}
    print(f"  {c}: text '{said}' / data {n}")
for s, d in perf["src"].items():
    nb = d["cls"]["buyout"]["n"]
    print(f"  {s}: {d['n_total']} funds in all, {nb} are buyout"
          f" ({nb / d['n_total']:.0%})")

print("\n3) What is missing")
print("  Indexes in tools.json:", list(tools), "→ no KOSPI series")
sp = tools["sp500"]
print(f"  S&P 500 indexed series {sp['dates'][0]} ~ {sp['dates'][-1]}"
      f" ({len(sp['dates'])} quarters)")
print("  → no PME for cash flows before the first quarter-end")
print("  Form PF type keys:", list(pf["types"]))
print("  → no private-credit key (abs stands in)")
print(f"  Form PF quarters {pf['quarters'][0]} ~ {pf['quarters'][-1]}")

print("\n4) Korean venture partnerships: registered ones only, by year")
vt = kr["vt"]
print(f"  asof {vt['asof']}, {vt['n']:,} funds, {vt['sec_total']} with a Secondary purpose"
      f" ({vt['sec_amt_total']} trillion won)")
pairs = [f"{y}:{n}" for y, n in zip(vt["years"], vt["count"])]
for i in range(0, len(pairs), 8):
    print("    " + "  ".join(pairs[i:i + 8]))
old = sum(n for y, n in zip(vt["years"], vt["count"]) if int(y) <= 2013)
print(f"  Registered in 2013 or earlier and still there: {old}"
      f" ({old / vt['n']:.1%}): liquidated old funds are not in the data")
