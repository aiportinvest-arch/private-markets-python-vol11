"""Capítulo 23: verifica con los datos los motivos escritos en las tablas de vacíos:
(1) celdas vacías de rendimiento y su causa, (2) tamaños de muestra, (3) series y
tipos ausentes, (4) sobrevivientes por año. Entradas: AIPORT_ROOT/data/*.json."""
import json, os, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch23/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda n: json.loads((ROOT / "data" / f"{n}.json").read_text("utf-8"))
perf, tools, pf, kr = J("perf"), J("tools"), J("pf"), J("kr")
CLS = ["buyout", "growth", "vc", "credit", "real", "sec"]
MIN = perf["min_n"]

print(f"1) Celdas: 2 fondos de pensiones × {len(CLS)} tipos × grupos de añada"
      f" {len(perf['buckets'])} = {2 * len(CLS) * len(perf['buckets'])} celdas")
print(f"  Muestra mínima para cuantiles: {MIN} (MINN en pipeline/build_data.py)")
why = Counter()
blank = {k: 0 for k in ("irr", "tvpi", "dpi")}
for s, d in perf["src"].items():
    for c in CLS:
        for b in d["cls"][c]["by_vintage"]:
            for k in blank:
                blank[k] += b[k] is None
            if b["irr"] is None:
                why["fondos < 5" if b["n"] < MIN else "hay fondos, pocas TIR"] += 1
                if b["n"] >= MIN:
                    print(f"  {s} {c} {b['b']}: n={b['n']}, TIR vacía,"
                          f" TVPI {b['tvpi']}")
al = perf["src"]["calpers"]["cls"]["all"]["by_vintage"][-1]
print(f"  (nota) calpers, programa completo {al['b']}: n={al['n']}, TIR {al['irr']}")
print("  Celdas vacías:", blank)
print("  Causa de las TIR vacías:", dict(why))
for s, d in perf["src"].items():
    full = [c for c in CLS if all(b["irr"] for b in d["cls"][c]["by_vintage"])]
    none = [c for c in CLS
            if not any(b["irr"] for b in d["cls"][c]["by_vintage"])]
    print(f"  {s}: tipos con los seis grupos {full or 'ninguno'},"
          f" tipos sin ninguno {none}")

print("\n2) Tamaños de muestra del texto, verificados en los datos")
for c, said in (("sec", "de 4 a 8"), ("real", "unos diez")):
    n = {s: d["cls"][c]["n"] for s, d in perf["src"].items()}
    print(f"  {c}: texto '{said}' / datos {n}")
for s, d in perf["src"].items():
    nb = d["cls"]["buyout"]["n"]
    print(f"  {s}: {d['n_total']} fondos en total, {nb} son buyout"
          f" ({nb / d['n_total']:.0%})")

print("\n3) Lo que no está")
print("  Índices en tools.json:", list(tools), "→ no hay serie KOSPI")
sp = tools["sp500"]
print(f"  Serie indexada S&P 500 {sp['dates'][0]} ~ {sp['dates'][-1]}"
      f" ({len(sp['dates'])} trimestres)")
print("  → sin PME para flujos anteriores al primer fin de trimestre")
print("  Claves de tipo de Form PF:", list(pf["types"]))
print("  → no hay clave de crédito privado (se usa abs)")
print(f"  Trimestres de Form PF {pf['quarters'][0]} ~ {pf['quarters'][-1]}")

print("\n4) Sociedades coreanas de capital riesgo: solo las registradas, por año")
vt = kr["vt"]
print(f"  asof {vt['asof']}, {vt['n']:,} fondos, {vt['sec_total']} con propósito Secondary"
      f" ({vt['sec_amt_total']} billones de wones)")
pairs = [f"{y}:{n}" for y, n in zip(vt["years"], vt["count"])]
for i in range(0, len(pairs), 8):
    print("    " + "  ".join(pairs[i:i + 8]))
old = sum(n for y, n in zip(vt["years"], vt["count"]) if int(y) <= 2013)
print(f"  Registradas en 2013 o antes que siguen: {old}"
      f" ({old / vt['n']:.1%}): las liquidadas no están en los datos")
