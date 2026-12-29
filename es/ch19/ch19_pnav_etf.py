"""Capítulo 19: recalcula desde market.json la brecha P/NAV (tracking)
y el error de seguimiento (etftrack), y los coteja con la pantalla."""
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
print("Fecha", M["asof"], "/ trimestres", M["quarters"][0], "~", M["quarters"][-1])

# 1) tracking: último valor y z por nombre, media trimestral (10+ nombres)
rows = []
for tk in M["bdc"]:
    v = [x for x in M["pnav"][tk] if x is not None]
    z = (v[-1] - st.mean(v)) / st.stdev(v) if len(v) > 6 else None
    rows.append((tk, v[-1], st.mean(v), z))
avg = []
for i in range(len(M["quarters"])):
    v = [M["pnav"][tk][i] for tk in M["bdc"]
         if M["pnav"][tk][i] is not None]
    avg.append(st.mean(v) if len(v) >= 10 else None)
a_last = [x for x in avg if x is not None][-1]
lasts = sorted(r[1] - 1 for r in rows)
print(f"\n[P/NAV] cesta, último {a_last * 100 - 100:+.1f}% · con descuento "
      f"{sum(x < 0 for x in lasts)}/{len(rows)}\n  mediana del último "
      f"{st.median(lasts) * 100:+.1f}% · rango {lasts[0] * 100:+.1f}%"
      f" ~ {lasts[-1] * 100:+.1f}%")
for tk, last, mean, z in sorted(rows, key=lambda r: r[3])[:3]:
    print(f"  z baja {tk:5} último {(last - 1) * 100:+6.1f}%  media "
          f"{(mean - 1) * 100:+6.1f}%  z {z:+.1f}")
print(f"  nombres con z < -1: {sum(r[3] < -1 for r in rows)}")


# 2) etftrack: ETF frente a la cesta en cada pestaña
def dret(k):
    a = M["idx"][k]
    return [0.0] + [a[i] / a[i - 1] - 1 for i in range(1, len(a))]


def corr(a, b):
    ma, mb = st.mean(a), st.mean(b)
    s = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return s / math.sqrt(sum((x - ma) ** 2 for x in a)
                         * sum((y - mb) ** 2 for y in b))


print(f"\n[ETF] {len(M['days'])} días; tab ETF cesta corr. error dif. acum.")
for tab, u in M["uni"].items():
    e, b = u["etf"], u["key"]
    ed, bd = dret(e), dret(b)
    te = st.stdev([x - y for x, y in zip(ed, bd)]) * math.sqrt(252)
    gap = M["idx"][e][-1] / M["idx"][b][-1] - 1
    print(f"  {tab:6} {e:5} {b:4} {corr(ed, bd):5.2f} {te * 100:6.1f}%"
          f" {gap * 100:+7.1f}%")

# 3) días en que un índice diario de cesta no se movió (rendimiento 0)
flat = {k: sum(a[i] == a[i - 1] for i in range(1, len(a)))
        for k, a in M["idx"].items() if k in ("BDC", "MGR", "VC", "SEC")}
print("\nDías con rendimiento cero:", flat)
