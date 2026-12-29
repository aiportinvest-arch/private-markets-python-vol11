"""Capítulo 19: pasa a Python la regla diaria de peso de voltarget,
la aplica a las cestas y cambia objetivo, ventana y costo."""
import json
import math
import os
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch19/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
M = json.loads((ROOT / "data/market.json").read_text(encoding="utf-8"))


def stats(arr):                  # rend. anual, volatilidad, caída máxima
    rr = [arr[i] / arr[i - 1] - 1 for i in range(1, len(arr))]
    pk, mdd = -math.inf, 0.0
    for v in arr:
        pk = max(pk, v)
        mdd = min(mdd, v / pk - 1)
    cagr = (arr[-1] / arr[0]) ** (252 / (len(arr) - 1)) - 1
    return cagr, st.stdev(rr) * math.sqrt(252), mdd


def voltarget(k, T=0.12, Lb=40, cap=1.0, cost=0.0):
    a = M["idx"][k]
    r = [0.0] + [a[i] / a[i - 1] - 1 for i in range(1, len(a))]
    w = [0.0] * len(r)
    v1 = v2 = 100.0
    A, B = [v1], [v2]
    for i in range(1, len(r)):
        s = r[max(0, i - Lb):i]          # sin el día i: solo hasta ayer
        vol = st.stdev(s) * math.sqrt(252) if len(s) >= 10 else None
        w[i] = min(cap, T / vol) if vol else 1.0
        turn = abs(w[i] - w[i - 1]) if i > 1 else 0.0
        v1 *= 1 + r[i] * w[i] - cost * turn
        v2 *= 1 + r[i]
        A.append(v1)
        B.append(v2)
    return stats(A), stats(B), st.mean(w[Lb:])


def show(label, res):
    (a1, a2, a3), (b1, b2, b3), w = res
    print(f"{label:11}{a1:+6.1%}{a2:6.1%}{a3:+7.1%} |{b1:+6.1%}"
          f"{b2:6.1%}{b3:+7.1%} |{w:5.0%}")


print("Fecha", M["asof"], "· días", len(M["days"]))
print("col.: estrategia (rend vol caída) | mantener (mismas 3) | peso medio")
for k in ("BDC", "BIZD", "MGR", "VC", "HF", "REAL", "SEC"):
    show(k, voltarget(k))
print("\nCesta BDC: T objetivo, L días de medición, cost costo por rotación")
for T, Lb in ((0.08, 40), (0.12, 20), (0.12, 120), (0.20, 40)):
    show(f"T{T:.0%} L{Lb}", voltarget("BDC", T, Lb))
for c in (0.001, 0.003):
    show(f"cost {c * 1e4:.0f}bp", voltarget("BDC", cost=c))
