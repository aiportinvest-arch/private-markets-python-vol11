"""Capítulo 14: recalcula el panel 03 de la vista de deuda, «Apalancamiento de
BDC cotizadas», desde data/series.json, y también como pasivos ÷ capital."""
import json
import os
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea las salidas en ch14/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
S = json.loads((ROOT / "data" / "series.json").read_text(encoding="utf-8"))
M = json.loads((ROOT / "data" / "mgr.json").read_text(encoding="utf-8"))
Q = S["quarters_fin"]
print(f"{len(S['bdc'])} BDC, trimestres {Q[0]}~{Q[-1]} ({len(Q)}), "
      f"al {S['asof']}")


def last(a):
    return next((v for v in reversed(a) if v is not None), None)


rows, dropped = [], []
for tk, d in S["bdc"].items():
    navq = sum(v is not None for v in d["nav"])
    if navq < 8:                       # condición de muestra de bdcStats
        dropped.append((tk, f"{navq} trimestres de VL"))
        continue
    li, a = d["liab"][-1], d["assets"][-1]
    if not (li and a):                 # regla: faltan las últimas celdas
        dropped.append((tk, "sin pasivos/activos en el último trimestre"))
        continue
    da = last(d["liab"]) / last(d["assets"])
    eq = last(d["eq"])
    rows.append((tk, da, li / (a - li), eq))

rows.sort(key=lambda r: -r[1])
print()
print(" nombre pas./act.  pas./(act.-pas.)")
for tk, da, de, _ in rows:
    print(f" {tk:<5}  {da:8.1%}   {de:8.1%}")
das = [r[1] for r in rows]
des = [r[2] for r in rows]
print()
print(f"Barras {len(rows)}, excluidas {len(dropped)} {dropped}")
print(f"Mediana pasivos/activos {st.median(das):.1%} "
      f"(máx. {max(das):.1%}, mín. {min(das):.1%})")
print(f"Mediana pasivos/capital, mismas firmas {st.median(des):.1%}")
m = st.median(das)
print(f"Mediana {m:.1%} convertida: {m:.3f}/(1-{m:.3f}) = "
      f"{m / (1 - m):.1%}")

# cuánto coincide la partida de capital (eq) con activos menos pasivos
gap = {tk: abs(eq - (S["bdc"][tk]["assets"][-1]
                     - S["bdc"][tk]["liab"][-1])) / eq
       for tk, _, _, eq in rows if eq}
big = max(gap, key=gap.get)
print(f"Capital reportado vs (activos-pasivos): mediana "
      f"{st.median(gap.values()):.2%}, máx. {gap[big]:.2%} ({big})")

print()
print("Panel 03 de capital privado: gestoras pas./act. (misma fecha)")
for r in M["listed"]:
    v = "vacío" if r["lev"] is None else f"{r['lev']:.1%}"
    print(f"  {r['t']:<5} {v}")
