"""Capítulo 11: recalcula los dos denominadores de una misma «cuota» (resumen
frente a privado vs público) con kr.json y lee los valores de Form PF."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch11/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
KR = json.loads((ROOT / "data/kr.json").read_text(encoding="utf-8"))
PF = json.loads((ROOT / "data/pf.json").read_text(encoding="utf-8"))
N = KR["nav"]
M, P, PUB = N["months"], N["private"], N["public_total"]
LINES = ["부동산", "특별자산"]

# como pubpriView: los vacíos se suman como 0 (|| 0)
priv = [sum((P[l][i] or 0) for l in LINES) for i in range(len(M))]
ov = [priv[i] / P["합계"][i] * 100 for i in range(len(M))]
pp = [priv[i] / (priv[i] + PUB[i]) * 100 for i in range(len(M))]
print("al", N["asof"], "meses", len(M), M[0], "~", M[-1])
for i in (0, len(M) - 13, len(M) - 1):
    print(f"{M[i]} inmob.+esp. {priv[i]:5.1f} bill., privados {P['합계'][i]:5.1f} bill.,"
          f" públicos {PUB[i]:5.1f} bill.")
    print(f"        modo resumen {ov[i]:5.2f}% | modo privado vs público {pp[i]:5.2f}%")
k = max(range(len(M)), key=lambda i: pp[i])
print(f"modo privado vs público, máximo {pp[k]:.2f}% ({M[k]})")
nulls = sum(P[l][i] is None for l in LINES for i in range(len(M)))
print("meses vacíos en las dos líneas:", nulls)
for l in LINES:
    a = P[l]
    print(f"{ {'부동산': 'inmobiliario', '특별자산': 'activos especiales'}[l]}: último {a[-1]:.1f} bill., hace un año {a[-13]:.1f} bill.,"
          f" cambio a 1 año {(a[-1] / a[-13] - 1) * 100:+.1f}%")

# si falta un mes en una línea: borra el último de activos especiales (copia)
sp = list(P["특별자산"])
sp[-1] = None
priv2 = P["부동산"][-1] + (sp[-1] or 0)
print(f"supuesto: último mes sin activos especiales, privado vs público"
      f" {priv2 / (priv2 + PUB[-1]) * 100:.2f}% (antes {pp[-1]:.2f}%)")

# fondos inmobiliarios del Form PF (EE. UU.)
T, Q = PF["types"]["re"], PF["quarters"]
for i in (-2, -1):
    print(f"Form PF {Q[i]}: {T['n'][i]:,.0f} fondos, neto {T['nav'][i]:,.0f}B,"
          f" brutos {T['gav'][i]:,.0f}B, deuda/brutos {T['borrow_pct'][i]:.1%}")
g, n, b = T["gav"][-1], T["nav"][-1], T["borrow_pct"][-1]
print(f"brutos/neto {g / n:.3f}x, {1 / (1 - b):.3f}x si solo hubiera deuda,"
      f" otros pasivos {(g - n) / g - b:.1%} de los brutos")
