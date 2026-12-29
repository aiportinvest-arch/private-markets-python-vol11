"""Capítulo 15: recalcula la pantalla de coste de cobertura (pages.js fxhedge) con
data/extra.json y mide cuánto cambia el resultado al redondear el control."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea las salidas en ch15/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
E = json.loads((ROOT / "data" / "extra.json").read_text(encoding="utf-8"))
R = E["rates"]
Q, cost = R["quarters"], R["hedge_cost"]
print(f"Trimestres de tasas {Q[0]}~{Q[-1]} ({len(Q)})")

# hedge_cost = EE. UU. 3 meses - CD coreano 91 días (build_extra.py línea 32)
bad = [q for q, c, u, k in zip(Q, cost, R["us3m"], R["kr_cd91"])
       if abs(c - (u - k)) > 0.0015]
print(f"Trimestres en que dif. != EE. UU. 3m - CD 91d: {bad or 'ninguno'}")
print()
print("últimos 6 trim.  EE.UU.3m  CD 91d  difer.")
for q, u, k, c in list(zip(Q, R["us3m"], R["kr_cd91"], cost))[-6:]:
    print(f"  {q}     {u:6.3f}   {k:6.3f}  {c:+6.3f}")
neg = [q for q, c in zip(Q, cost) if c < 0]
print(f"Trimestres con diferencial negativo (cubrir rinde) {len(neg)}: "
      f"{neg[0] if neg else '-'} ~ {neg[-1] if neg else '-'}")
print(f"Trimestre más alto {Q[cost.index(max(cost))]} {max(cost):.3f} pp")
us = R["us10y"][-1] - R["us2y"][-1]
kr = R["kr10y"][-1] - R["kr3y"][-1]
print(f"Pendiente, mismo trimestre: EE. UU. 10a-2a {us:+.2f} pp, "
      f"Corea 10a-3a {kr:+.2f} pp")
print()

cur = next(c for c in reversed(cost) if c is not None)
slider = round(cur * 10) / 10          # Math.round(cur * 10) / 10
print(f"Diferencial actual {cur:.3f} pp -> control inicial {slider:.1f} pp")


def hedge(A=1000, H=0.80, Y=3, S=0.009):
    yr = A * H * S
    return yr, yr * Y, H * S


for lab, s in [("control", slider), ("dato", cur)]:
    yr, tot, drag = hedge(S=s / 100)
    print(f"  {lab:<7} {s:5.3f} pp: anual {yr:5.2f}, 3a {tot:5.2f}, "
          f"lastre {drag:.3%}")
print()
print("Coste anual por ratio (activos 1,000, diferencial = control)")
for H in [0.0, 0.5, 0.8, 1.0]:
    print(f"  {H:4.0%}: {hedge(H=H, S=slider / 100)[0]:5.1f}")
print()
# cálculo presente en el código que no se muestra (g = 0.09)
A, Y, g = 1000, 3, 0.09
gross = A * ((1 + g) ** Y - 1)
yr, tot, _ = hedge(S=slider / 100)
print(f"Cálculo sin usar: ganancia a 3 años al 9% {gross:.1f}, "
      f"menos cobertura {gross - tot:.1f} ({tot / gross:.1%} menos)")
