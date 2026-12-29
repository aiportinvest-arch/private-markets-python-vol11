"""Chapter 11: recompute the real estate tab's P/B screen (trackingPB) from site data.
Join the universe (market.json) to the ratios (dart.json); compare mean and median."""
import json
import math
import os
import statistics as st
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch11/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
MK = json.loads((ROOT / "data/market.json").read_text(encoding="utf-8"))
DT = json.loads((ROOT / "data/dart.json").read_text(encoding="utf-8"))
U = MK["uni"]["real"]
KIND, Q = U["kind"], DT["quarters"]
print("universe", len(U["tk"]), "names:", dict(Counter(KIND.values())))
tks = [t for t in U["tk"] if t in DT["corps"]]
print("names with ratios", len(tks), "currency",
      dict(Counter(MK["ccy"].get(t) for t in tks)))


def last(a):
    v = [x for x in a if x is not None]
    return v[-1] if v else None


lp = {t: last(DT["corps"][t]["pbr"]) for t in tks}
have = {t: v for t, v in lp.items() if v is not None}
print(f"with a latest P/B {len(have)}, below 1x"
      f" {sum(v < 1 for v in have.values())}")
by = {}
for t, v in have.items():
    by.setdefault(KIND[t], []).append(v)
for k, v in sorted(by.items()):
    print(f"  {k:<8} {len(v):>2} names, median {st.median(v):5.2f}"
          f" below 1x {sum(x < 1 for x in v)}")
print("  mortgage:", ", ".join(f"{t} {lp[t]:.2f}"
                           for t in tks if KIND[t] == "mortgage"))

# screen's mean P/B: only quarters where at least half the names have a value
need = math.ceil(len(tks) / 2)
avg, med = [], []
for i in range(len(Q)):
    v = [DT["corps"][t]["pbr"][i] for t in tks
         if DT["corps"][t]["pbr"][i] is not None]
    avg.append(st.mean(v) if len(v) >= need else None)
    med.append(st.median(v) if len(v) >= need else None)
j = max((i for i in range(len(Q)) if avg[i]), key=lambda i: avg[i])
top = max(tks, key=lambda t: DT["corps"][t]["pbr"][j] or 0)
print(f"latest mean P/B {last(avg):.2f}x, latest median {last(med):.2f}x")
print(f"peak mean P/B {avg[j]:.2f}x ({Q[j]}), median that quarter"
      f" {med[j]:.2f}x, largest value {top} {DT['corps'][top]['pbr'][j]:.1f}x")
kr = [t for t in tks if MK["ccy"].get(t) == "KRW"]
firsts = [next((i for i, v in enumerate(DT["corps"][t]["pbr"])
                if v is not None), None) for t in kr]
print("first P/B quarter, Korean names", Q[min(i for i in firsts if i is not None)],
      "/ Korean names with no P/B at all",
      [t for t, i in zip(kr, firsts) if i is None])
for name in ("pe", "vc", "hf", "sec", "credit"):
    n = sum(t in DT["corps"] for t in MK["uni"][name]["tk"])
    print(f"{name}: {n} of {len(MK['uni'][name]['tk'])} names have ratios")
