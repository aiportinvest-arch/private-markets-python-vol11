"""Capítulo 12: vuelve a contar las presentaciones estimadas como secundarias.
Cifras trimestrales y totales, puesto en la animación y palabra del top 20."""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch12/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
FD = json.loads((ROOT / "data/formd.json").read_text(encoding="utf-8"))
Q, C = FD["quarters"], FD["cls"]
ALL = ["pe", "vc", "hf", "credit", "real", "sec"]

sec = C["sec"]["n"]
print("al", FD["asof"], "trimestres", Q[0], "~", Q[-1], len(Q))
print("presentaciones secundarias estimadas: última", sec[-1], "total", sum(sec))
for i, q in enumerate(Q):
    v = [C[k]["n"][i] for k in ALL]
    rank = 1 + sum(x > C["sec"]["n"][i] for x in v)
    print(f"{q} {sec[i]:>3} pres., vendido {C['sec']['sold'][i]:5.2f}B,"
          f" puesto {rank} de seis")
tot = {k: sum(C[k]["n"]) for k in ALL + ["unk"]}
print("totales por tipo:", ", ".join(f"{k} {v}" for k, v in tot.items()))
raw = Counter()
for d in FD["raw_types_n"].values():
    raw.update(d)
print("tipo de fondo SEC (casilla original), totales:")
for k, v in raw.most_common():
    print(f"  {k:<22} {v:>6}")
print("suma: tipos SEC", sum(raw.values()), "/ clases del sitio", sum(tot.values()))

# qué palabra atrapó el top 20 (4 trimestres, por monto vendido)
pat = re.compile(r"secondar|continuation|strategic partners", re.I)
hit = Counter()
for r in FD["top"]["sec"]:
    w = pat.search(r["name"]).group(0).lower()
    hit[w] += 1
print("palabras que atraparon el top", len(FD["top"]["sec"]), ":", dict(hit))
print("solo por 'strategic partners' (nombre, trimestre, millones $):")
for r in FD["top"]["sec"]:
    if not re.search(r"secondar|continuation", r["name"], re.I):
        print(f"  {r['name'][:44]:<44} {r['q']} {r['sold'] / 1e6:>5,.0f}M")
s20 = sum(r["sold"] for r in FD["top"]["sec"]) / 1e9
s4 = sum(C["sec"]["sold"][-4:])
print(f"vendido por el top 20 {s20:.2f}B / total 4 trimestres {s4:.2f}B")
big = FD["top"]["sec"][0]
print(f"n.º 1 {big['name']}: {big['sold'] / 1e9:.2f}B, inversionistas {big['inv']:.0f}")
