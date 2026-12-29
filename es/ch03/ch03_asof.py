"""Capítulo 3: cuenta las 16 fuentes de sources.json y mide los desfases de fechas.
Compara además la fecha de la tabla con la que anota cada archivo."""
import datetime as dt
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch03/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def load(name):
    f = ROOT / "data" / f"{name}.json"
    return json.loads(f.read_text(encoding="utf-8"))


def to_date(s):                     # los cuatro formatos de la tabla
    s = s.strip()
    if len(s) == 6 and s[4] == "Q":                      # 2025Q4
        y, m = int(s[:4]), int(s[5]) * 3                  # último mes
        nxt = dt.date(y + m // 12, m % 12 + 1, 1)
        return nxt - dt.timedelta(days=1)                # fin del trimestre
    for fmt in ("%Y-%m-%d", "%d-%b-%Y", "%Y%m%d"):       # 31-DEC-2025, 20261031
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    if len(s) == 4:                                      # 2025
        return dt.date(int(s), 12, 31)
    raise ValueError(s)


S = load("sources")
print(len(S["sources"]), "fuentes, generadas el", S["built"])
TABS = ["pe", "vc", "hf", "credit", "real", "sec", "tools"]
print("\ntab  fuentes  fecha más antigua ~ más reciente  días")
for tab in TABS:
    rows = [s for s in S["sources"] if tab in s["sets"]]
    ds = sorted((to_date(s["asof"]), s["id"]) for s in rows)
    gap = (ds[-1][0] - ds[0][0]).days
    print(f"{tab:6s} {len(rows):4d}   {ds[0][0]} ({ds[0][1]:7s}) ~"
          f" {ds[-1][0]} ({ds[-1][1]:6s}) {gap:4d}")
six = [s["id"] for s in S["sources"] if all(t in s["sets"] for t in TABS[:6])]
print("fuentes usadas por las seis pestañas de tipo:", six)

pf, kr = load("pf"), load("kr")
a, b = to_date(pf["asof"]), dt.date.fromisoformat(kr["nav"]["asof"])
print(f"\nResumen PE, dos líneas: {pf['asof']}({a}) y {b}: {(b - a).days} días")

own = {"formpf": pf["asof"], "formd": load("formd")["asof"],
       "secfin": load("mgr")["asof"], "fscnav": kr["nav"]["asof"],
       "kofia": kr["report"]["asof"], "kvic": kr["fof"]["asof"],
       "kvic(vt)": kr["vt"]["asof"], "mkt": load("market")["asof"],
       "opt": load("options")["asof"], "dart": load("dart")["asof"],
       "idx": load("tools")["sp500"]["asof"]}
print("\nfecha de la tabla frente a la que anota cada archivo")
tab = {s["id"]: s["asof"] for s in S["sources"]}
for k, v in own.items():
    t = tab[k.split("(")[0]]
    mark = "igual" if to_date(t) == to_date(v) else "distinta"
    print(f"  {k:9s} tabla {t:11s} archivo {v:11s} {mark}")
rq = load("extra")["rates"]["quarters"][-1]
print(f"  rate      tabla {tab['rate']:11s} el archivo de tasas no fecha;"
      f" último trimestre {rq}")
