"""Capítulo 11: recalcula la pantalla de P/B (trackingPB) de la pestaña inmobiliaria.
Une el universo (market.json) con las razones (dart.json); compara media y mediana."""
import json
import math
import os
import statistics as st
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch11/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
MK = json.loads((ROOT / "data/market.json").read_text(encoding="utf-8"))
DT = json.loads((ROOT / "data/dart.json").read_text(encoding="utf-8"))
U = MK["uni"]["real"]
KIND, Q = U["kind"], DT["quarters"]
print("universo", len(U["tk"]), "emisores:", dict(Counter(KIND.values())))
tks = [t for t in U["tk"] if t in DT["corps"]]
print("emisores con razones", len(tks), "moneda",
      dict(Counter(MK["ccy"].get(t) for t in tks)))


def last(a):
    v = [x for x in a if x is not None]
    return v[-1] if v else None


lp = {t: last(DT["corps"][t]["pbr"]) for t in tks}
have = {t: v for t, v in lp.items() if v is not None}
print(f"con P/B reciente {len(have)}, menos de 1x"
      f" {sum(v < 1 for v in have.values())}")
by = {}
for t, v in have.items():
    by.setdefault(KIND[t], []).append(v)
for k, v in sorted(by.items()):
    print(f"  {k:<8} {len(v):>2} emisores, mediana {st.median(v):5.2f}"
          f" bajo 1x {sum(x < 1 for x in v)}")
print("  hipotecarios:", ", ".join(f"{t} {lp[t]:.2f}"
                           for t in tks if KIND[t] == "mortgage"))

# P/B medio de pantalla: solo trimestres con al menos la mitad de emisores
need = math.ceil(len(tks) / 2)
avg, med = [], []
for i in range(len(Q)):
    v = [DT["corps"][t]["pbr"][i] for t in tks
         if DT["corps"][t]["pbr"][i] is not None]
    avg.append(st.mean(v) if len(v) >= need else None)
    med.append(st.median(v) if len(v) >= need else None)
j = max((i for i in range(len(Q)) if avg[i]), key=lambda i: avg[i])
top = max(tks, key=lambda t: DT["corps"][t]["pbr"][j] or 0)
print(f"P/B medio reciente {last(avg):.2f}x, mediana reciente {last(med):.2f}x")
print(f"P/B medio máximo {avg[j]:.2f}x ({Q[j]}), mediana ese trim."
      f" {med[j]:.2f}x, valor mayor {top} {DT['corps'][top]['pbr'][j]:.1f}x")
kr = [t for t in tks if MK["ccy"].get(t) == "KRW"]
firsts = [next((i for i, v in enumerate(DT["corps"][t]["pbr"])
                if v is not None), None) for t in kr]
print("primer trimestre con P/B (coreanos)", Q[min(i for i in firsts if i is not None)],
      "/ coreanos sin ningún P/B",
      [t for t, i in zip(kr, firsts) if i is None])
for name in ("pe", "vc", "hf", "sec", "credit"):
    n = sum(t in DT["corps"] for t in MK["uni"][name]["tk"])
    print(f"{name}: {n} de {len(MK['uni'][name]['tk'])} emisores con razones")
