"""Chapter 3: count the 16 sources in sources.json by tab and measure the date gaps.
Also checks the source-table date against each data file's own date."""
import datetime as dt
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch03/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def load(name):
    f = ROOT / "data" / f"{name}.json"
    return json.loads(f.read_text(encoding="utf-8"))


def to_date(s):                     # the four formats mixed in the source table
    s = s.strip()
    if len(s) == 6 and s[4] == "Q":                      # 2025Q4
        y, m = int(s[:4]), int(s[5]) * 3                  # last month of quarter
        nxt = dt.date(y + m // 12, m % 12 + 1, 1)
        return nxt - dt.timedelta(days=1)                # quarter end
    for fmt in ("%Y-%m-%d", "%d-%b-%Y", "%Y%m%d"):       # 31-DEC-2025, 20261031
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    if len(s) == 4:                                      # 2025
        return dt.date(int(s), 12, 31)
    raise ValueError(s)


S = load("sources")
print(len(S["sources"]), "sources, built on", S["built"])
TABS = ["pe", "vc", "hf", "credit", "real", "sec", "tools"]
print("\ntab    srcs   earliest date ~ latest date        gap")
for tab in TABS:
    rows = [s for s in S["sources"] if tab in s["sets"]]
    ds = sorted((to_date(s["asof"]), s["id"]) for s in rows)
    gap = (ds[-1][0] - ds[0][0]).days
    print(f"{tab:6s} {len(rows):4d}   {ds[0][0]} ({ds[0][1]:7s}) ~"
          f" {ds[-1][0]} ({ds[-1][1]:6s}) {gap:4d} d")
six = [s["id"] for s in S["sources"] if all(t in s["sets"] for t in TABS[:6])]
print("sources used by all six type tabs:", six)

pf, kr = load("pf"), load("kr")
a, b = to_date(pf["asof"]), dt.date.fromisoformat(kr["nav"]["asof"])
print(f"\nPE overview, two lines: {pf['asof']}({a}) vs {b}: {(b - a).days} days")

own = {"formpf": pf["asof"], "formd": load("formd")["asof"],
       "secfin": load("mgr")["asof"], "fscnav": kr["nav"]["asof"],
       "kofia": kr["report"]["asof"], "kvic": kr["fof"]["asof"],
       "kvic(vt)": kr["vt"]["asof"], "mkt": load("market")["asof"],
       "opt": load("options")["asof"], "dart": load("dart")["asof"],
       "idx": load("tools")["sp500"]["asof"]}
print("\nsource-table date vs the date the data file records")
tab = {s["id"]: s["asof"] for s in S["sources"]}
for k, v in own.items():
    t = tab[k.split("(")[0]]
    mark = "same" if to_date(t) == to_date(v) else "differ"
    print(f"  {k:9s} table {t:12s} file {v:12s} {mark}")
rq = load("extra")["rates"]["quarters"][-1]
print(f"  rate      table {tab['rate']:12s} rate file (extra) has no date,"
      f" last quarter {rq}")
