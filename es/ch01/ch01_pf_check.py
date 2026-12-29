"""Capítulo 1: recalcula el resumen y la comparación de tipos con pf/kr.json.
Calculado con datos públicos (estadísticas Form PF, patrimonio de la FSC)."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch01/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
pf = json.loads((ROOT / "data" / "pf.json").read_text(encoding="utf-8"))
kr = json.loads((ROOT / "data" / "kr.json").read_text(encoding="utf-8"))
Q, T = pf["quarters"], pf["types"]
last = len(Q) - 1
PFK = ["pe", "vc", "hf", "re", "abs", "oth"]          # mismo orden que pages.js:428
NAME = {"pe": "CapPriv", "vc": "Riesgo", "hf": "Cobert",
        "re": "Inmob", "abs": "Tituliz", "oth": "Otros"}


def yoy_at(a, i):                                     # pages.js:432
    if i >= 4 and a[i] is not None and a[i - 4]:
        return a[i] / a[i - 4] - 1
    return None


def c3_at(a, i):                                      # c3 en pages.js:485
    return (a[i] / a[i - 12]) ** (1 / 3) - 1 if a[i] and a[i - 12] else None


# 1) tamaño total: primer y último trimestre
tot = T["tot"]
years = last / 4
print(f"[1] periodo {Q[0]} - {Q[last]} ({years} años)")
print(f"    patrim. neto {tot['nav'][0]:,.0f} -> {tot['nav'][last]:,.0f} (mil M USD)"
      f"  x{tot['nav'][last] / tot['nav'][0]:.2f}"
      f"  anual {(tot['nav'][last] / tot['nav'][0]) ** (1 / years) - 1:.1%}")
print(f"    fondos {tot['n'][0]:,.0f} -> {tot['n'][last]:,.0f}"
      f"  x{tot['n'][last] / tot['n'][0]:.2f}")
for k, i in (("tot", 0), ("tot", last), ("pe", last)):
    avg = T[k]["nav"][i] * 1000 / T[k]["n"][i]      # mil M -> millones USD
    print(f"    patrimonio medio por fondo {k:3s} {Q[i]}: {avg:.0f} M USD")

# 2) misma aritmética que la tabla comparativa de tipos (panel 03)
rows = []
for k in PFK:
    a = T[k]["nav"]
    rows.append((k, T[k]["n"][last], a[last], yoy_at(a, last),
                 c3_at(a, last), T[k]["borrow_pct"][last],
                 a[last] - a[last - 4]))
six = sum(r[2] for r in rows)
print(f"\n[2] {Q[last]} tipos (base del peso: suma de seis {six:,.0f},"
      f" total Form PF {tot['nav'][last]:,.0f})")
print("tipo     fondos patrim.  peso6 p.tot      1a     3a  deuda")
for k, n, nav, y, c3, b, _ in rows:
    print(f"{NAME[k]:7s} {n:7,.0f} {nav:7,.0f} {nav / six:6.1%}"
          f" {nav / tot['nav'][last]:7.1%} {y:+6.1%} {c3:+6.1%} {b:5.1%}")
inc = {r[0]: r[6] for r in rows}
print(f"    aumento a 1 año: cap. privado {inc['pe']:,.0f}, riesgo {inc['vc']:,.0f}"
      f" -> {inc['pe'] / inc['vc']:.1f} veces")

# 3) cambio trimestral del patrimonio de capital privado: ¿se concentra en el 4T?
qoq = {1: [], 2: [], 3: [], 4: []}
for i in range(1, last + 1):
    a = T["pe"]["nav"]
    qoq[int(Q[i][-1])].append(a[i] / a[i - 1] - 1)
print("\n[3] capital privado: cambio frente al trimestre anterior (media)")
for qn, v in qoq.items():
    print(f"    Q{qn}: {sum(v) / len(v):+.2%} ({len(v)} observaciones)")

# 4) peso coreano: la línea PEF / total de fondos privados
nav = kr["nav"]["private"]
pef, allp = nav["PEF"][-1], nav["합계"][-1]
print(f"\n[4] Corea {kr['nav']['asof']}: PEF {pef:.2f} billones KRW / total privado"
      f" {allp:.1f} billones KRW = {pef / allp:.2%}")
