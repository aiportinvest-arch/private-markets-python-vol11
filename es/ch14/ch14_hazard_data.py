"""Capítulo 14: lee los datos del Form PF (data/pf.json) de la vista de riesgo
y liquidez; recalcula typeRisk, activos brutos/netos y la deuda."""
import json
import os
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea las salidas en ch14/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
pf = json.loads((ROOT / "data" / "pf.json").read_text(encoding="utf-8"))
PFK = ["pe", "vc", "hf", "re", "abs", "oth"]
NAME = {"pe": "Capital privado", "vc": "Capital riesgo", "hf": "Cobertura",
        "re": "Inmobiliario", "abs": "Titulizados", "oth": "Otros privados"}


def qoq(a):
    return [None if i == 0 or a[i] is None or not a[i - 1]
            else a[i] / a[i - 1] - 1 for i in range(len(a))]


def type_risk(nav):
    g = [x for x in qoq(nav) if x is not None]
    pk, dd = float("-inf"), []
    for v in nav:
        if v is None:
            continue
        pk = max(pk, v)
        dd.append(v / pk - 1)
    return {"vol": st.stdev(g) * 2 if len(g) >= 8 else None,
            "worst": min(g), "dd": min(dd),
            "neg": sum(x < 0 for x in g) / len(g), "n": len(g)}


def last(a):
    return next((v for v in reversed(a) if v is not None), None)


Q = pf["quarters"]
print(f"Form PF {Q[0]}~{Q[-1]}, {len(Q)} trimestres (al {pf['asof']})")
print()
print("tipo             var.  peor tr. caída máx  bajas   n")
for k in PFK:
    r = type_risk(pf["types"][k]["nav"])
    print(f"{NAME[k]:<15} {r['vol']:7.1%} {r['worst']:8.1%} "
          f"{r['dd']:8.1%} {r['neg']:7.0%} {r['n']:4d}")
print()
print("tipo             sin cambio  mejor tr.     T4   T1-3")
for k in PFK:
    g = qoq(pf["types"][k]["nav"])
    idx = [i for i in range(1, len(Q)) if g[i] is not None]
    z = sum(g[i] == 0 for i in idx)
    b = max(idx, key=lambda i: g[i])
    q4 = [g[i] for i in idx if Q[i].endswith("Q4")]
    ot = [g[i] for i in idx if not Q[i].endswith("Q4")]
    print(f"{NAME[k]:<15} {z:4d}  {Q[b]} {g[b]:6.1%}   "
          f"{st.mean(q4):7.1%} {st.mean(ot):7.1%}")
print()
print("tipo             bruto   neto br./net  deuda  activ.-10%")
for k in PFK:
    t = pf["types"][k]
    g, n, b = last(t["gav"]), last(t["nav"]), last(t["borrow_pct"])
    lev = g / n
    print(f"{NAME[k]:<15} {g:6.0f} {n:6.0f} {lev:5.2f}x {b:7.1%}"
          f"  {-0.10 * lev:7.1%}")
print("(activos brutos y netos: cuadros 2.1 y 2.3 del Form PF tal cual)")
print()
# deuda frente a bruto/neto: si deuda/bruto = b, entonces
# bruto/neto es cerca de 1/(1-b) (si no hay otros pasivos)
print("bruto/neto estimado desde la deuda = 1/(1-deuda)")
for k in PFK:
    t = pf["types"][k]
    b = last(t["borrow_pct"])
    real = last(t["gav"]) / last(t["nav"])
    print(f"  {NAME[k]:<16} estim. {1 / (1 - b):5.2f}x  real {real:5.2f}x")
