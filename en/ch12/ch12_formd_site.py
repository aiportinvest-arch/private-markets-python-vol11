"""Chapter 12: recount the filings estimated as secondaries from formd.json.
Quarterly and total counts, the replay rank, and which word caught the top 20."""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch12/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
FD = json.loads((ROOT / "data/formd.json").read_text(encoding="utf-8"))
Q, C = FD["quarters"], FD["cls"]
ALL = ["pe", "vc", "hf", "credit", "real", "sec"]

sec = C["sec"]["n"]
print("as of", FD["asof"], "quarters", Q[0], "~", Q[-1], len(Q))
print("estimated secondary filings: latest", sec[-1], "total", sum(sec))
for i, q in enumerate(Q):
    v = [C[k]["n"][i] for k in ALL]
    rank = 1 + sum(x > C["sec"]["n"][i] for x in v)
    print(f"{q} {sec[i]:>3} filings, sold {C['sec']['sold'][i]:5.2f}B,"
          f" rank {rank} of six")
tot = {k: sum(C[k]["n"]) for k in ALL + ["unk"]}
print("totals by type:", ", ".join(f"{k} {v}" for k, v in tot.items()))
raw = Counter()
for d in FD["raw_types_n"].values():
    raw.update(d)
print("SEC fund type (original field), totals:")
for k, v in raw.most_common():
    print(f"  {k:<22} {v:>6}")
print("sum: SEC types", sum(raw.values()), "/ site classes", sum(tot.values()))

# which word caught the top 20 (last 4 quarters, by amount sold)
pat = re.compile(r"secondar|continuation|strategic partners", re.I)
hit = Counter()
for r in FD["top"]["sec"]:
    w = pat.search(r["name"]).group(0).lower()
    hit[w] += 1
print("words that caught the top", len(FD["top"]["sec"]), ":", dict(hit))
print("caught only by 'strategic partners' (name, quarter, $ millions):")
for r in FD["top"]["sec"]:
    if not re.search(r"secondar|continuation", r["name"], re.I):
        print(f"  {r['name'][:44]:<44} {r['q']} {r['sold'] / 1e6:>5,.0f}M")
s20 = sum(r["sold"] for r in FD["top"]["sec"]) / 1e9
s4 = sum(C["sec"]["sold"][-4:])
print(f"top 20 sold {s20:.2f}B / last 4 quarters total {s4:.2f}B")
big = FD["top"]["sec"][0]
print(f"no. 1 {big['name']}: {big['sold'] / 1e9:.2f}B, investors {big['inv']:.0f}")
