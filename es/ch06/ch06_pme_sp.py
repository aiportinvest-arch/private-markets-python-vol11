"""Capítulo 6: recalcula KS-PME y Direct Alpha del ejemplo de la calculadora con
interpolación y un supuesto de dividendo."""
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch06_pme_fixed import ROWS, YEAR_MS, ms, pme  # noqa: E402

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch06/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
SP = json.loads((ROOT / "data/tools.json").read_text("utf-8"))["sp500"]
T = [ms(d) for d in SP["dates"]]
I0 = SP["idx"]
print(f"índice {len(T)} puntos  {SP['dates'][0]} a {SP['dates'][-1]}"
      f"  inicio {I0[0]}  final {I0[-1]}")
print('condición "sp500" in tl (build.py 138) ->', "sp500" in SP,
      f"/ máximo {max(I0)}")


def sp_index(log=True, div=0.0):   # pages.js idxAt (+ lineal, dividendo)
    def idx(t):
        if t < T[0] or t > T[-1]:
            return None
        i = next(k for k, x in enumerate(T) if x >= t)
        if i <= 0:
            v = I0[0]
        else:
            f = (t - T[i - 1]) / (T[i] - T[i - 1])
            if log:
                v = math.exp(math.log(I0[i - 1])
                             + f * (math.log(I0[i]) - math.log(I0[i - 1])))
            else:
                v = I0[i - 1] + f * (I0[i] - I0[i - 1])
        return v * (1 + div) ** ((t - T[0]) / YEAR_MS)
    return idx


def show(name, rows, nav, idx):
    dates = [d for d, _ in rows] + ["2025-12-31"]
    if any(idx(ms(d)) is None for d in dates):      # pme.err.range de pantalla
        print(f"{name}: fuera del rango del índice -> no se calcula")
        return
    ks, da = pme(rows, nav, "2025-12-31", idx)
    print(f"KS-PME {ks:.4f}  Direct Alpha {da * 100:+.2f}%  {name}")


for nav in (600, 700, 800):
    show(f"valor {nav}", ROWS, nav, sp_index())
show("interpolación lineal", ROWS, 700, sp_index(log=False))
show("dividendo supuesto 1.5%", ROWS, 700, sp_index(div=0.015))
show("primer aporte 2016-06-30", [("2016-06-30", -250)] + ROWS[1:], 700,
     sp_index())

idx = sp_index()
a, b = idx(ms("2019-03-31")), idx(ms("2025-12-31"))
yrs = (ms("2025-12-31") - ms("2019-03-31")) / YEAR_MS
print(f"\n2019-03-31 índice {a:.2f} -> 2025-12-31 índice {b:.2f}"
      f"  {((b / a) ** (1 / yrs) - 1) * 100:.2f}% anual ({yrs:.2f} años)")
mid = (T[0] + T[1]) / 2
print(f"punto medio de los dos primeros: log {idx(mid):.3f}"
      f"  lineal {sp_index(log=False)(mid):.3f}")
