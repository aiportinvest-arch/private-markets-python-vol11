"""Chapter 10: count whether the 80-100 day quarter filter empties Q4,
then follow build_pik.py's "annual - (Q1..Q3)" fill with synthetic numbers."""
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch10/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
S = json.loads((ROOT / "data/series.json").read_text(encoding="utf-8"))
Q = S["quarters_fin"]

# 1) cells with a value, by quarter label (20 BDCs)
for key in ("nav", "nii", "div"):
    c, tot = Counter(), Counter()
    for d in S["bdc"].values():
        for q, v in zip(Q, d[key]):
            tot[q[-2:]] += 1
            c[q[-2:]] += v is not None
    print(f"{key:>4}: " + "  ".join(f"{k} {c[k]}/{tot[k]}"
                                    for k in ("Q1", "Q2", "Q3", "Q4")))
# NII cells by name: digit = quarter with a value, x = empty
print("net investment income cells (from 2022Q1):")
for t, d in S["bdc"].items():
    row = "".join("x" if v is None else q[-1] for q, v in zip(Q, d["nii"]))
    if row.replace("123x", "") != "123":
        print(f"  {t:<5} {row}")
print("  all the others: 123x123x123x123x123")
miss = [t for t, d in S["bdc"].items() if d["nii"][-1] is None]
print("last quarter", Q[-1], "with empty NII:", ", ".join(miss))

# 2) does the table's annualized NII/equity match the two dates?
MG = json.loads((ROOT / "data/mgr.json").read_text(encoding="utf-8"))
for r in MG["bdc"]:
    n, e = r["nii_q"], r["equity"]
    if not n or not e or n["d"] != e["d"]:
        print(f"  {r['t']:<5} NII {n['d'] if n else 'none'}"
              f" / equity {e['d'] if e else 'none'} → {r['nii_roe']}")

# 3) pik.json is built, but does any screen code read it?
pages = (ROOT / "app/pages.js").read_text(encoding="utf-8")
pik = json.loads((ROOT / "data/pik.json").read_text(encoding="utf-8"))
print("names in pik.json", len(pik["pik"]),
      "/ occurrences of 'pik' in pages.js", pages.count("pik"))

# 4) synthetic: the Q4 fill in build_pik.flows
#    Q1-Q3 are reported quarters; Q4 is annual minus those.
qv = {"2024Q1": 100.0, "2024Q2": 104.0, "2024Q3": 107.0}
av = {"2024": 420.0}
st = {}
for q in (1, 2, 3, 4):
    lab = f"2024Q{q}"
    if lab in qv:
        st[lab] = qv[lab]
    elif q == 4 and all(f"2024Q{k}" in qv for k in (1, 2, 3)):
        st[lab] = av["2024"] - sum(qv[f"2024Q{k}"] for k in (1, 2, 3))
print("synthetic: filled Q4", st["2024Q4"])
# Q2 was restated but the quarter cell keeps the first value
qv_old = dict(qv, **{"2024Q2": 98.0})
q4_bad = av["2024"] - sum(qv_old[f"2024Q{k}"] for k in (1, 2, 3))
print("synthetic: with the old Q2 value, Q4 is", q4_bad,
      f"(gap {q4_bad - st['2024Q4']:+.1f}, all landing in Q4)")
