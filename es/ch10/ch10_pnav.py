"""Capítulo 10: recalcula el resumen de P/VL y la prueba de rezago del VL
(navLagView) con market.json y series.json y los compara con la pantalla."""
import json
import math
import os
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch10/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
M = json.loads((ROOT / "data/market.json").read_text(encoding="utf-8"))
S = json.loads((ROOT / "data/series.json").read_text(encoding="utf-8"))
Q, B = M["quarters"], M["bdc"]

# 1) P/VL: mediana, media y número con descuento por trimestre
print("trim.    n mediana media  bajo1")
for i, q in enumerate(Q):
    v = [M["pnav"][t][i] for t in B if M["pnav"][t][i]]
    if q in ("2022Q3", "2024Q2", "2025Q3", "2026Q3"):
        print(f"{q} {len(v):>4} {st.median(v):6.3f} {st.mean(v):5.3f}"
              f" {sum(x < 1 for x in v):>5}")
last = {t: [x for x in M["pnav"][t] if x][-1] for t in B}
avg = st.mean(last.values())
print(f"frase de pantalla: media {avg * 100 - 100:+.1f}%,"
      f" {sum(v < 1 for v in last.values())} de {len(B)} con descuento")
lo = sorted(last.items(), key=lambda x: x[1])
print("las tres más bajas:", ", ".join(f"{t} {v:.2f}" for t, v in lo[:3]))
print("las tres más altas:", ", ".join(f"{t} {v:.2f}" for t, v in lo[-3:]))
cur = {}
for t, d in S["bdc"].items():
    v = [x for x in d["nav"] if x is not None]
    cur[t] = v[-1] / max(v) - 1
near = sum(x > -0.10 for x in cur.values())
print(f"VL por acción a menos de 10% del máximo: {near}/{len(cur)},"
      f" la más baja {min(cur, key=cur.get)} {min(cur.values()):.1%}")

# 2) rehacer navLagView: índice de precio e índice de VL por acción
qi = {q: i for i, q in enumerate(Q)}
rows = []
for t, d in S["bdc"].items():
    px = [M["qidx"][t][qi[q]] if q in qi else None
          for q in S["quarters_fin"]]
    if px[0] is None or d["nav"][0] is None:
        print("excluida, sin valor del primer trimestre:", t)
        continue
    rows.append((t, px, d["nav"]))


def base(a):
    return [v / a[0] * 100 if v is not None else None for v in a]


def dd(a):
    pk, out = -math.inf, []
    for v in a:
        if v is None:
            out.append(None)
            continue
        pk = max(pk, v)
        out.append(v / pk - 1)
    return out


def avg_at(series, i):
    v = [s[i] for s in series if s[i] is not None]
    return st.mean(v) if len(v) >= math.ceil(len(series) / 2) else None


n = len(S["quarters_fin"])
ap = [avg_at([base(r[1]) for r in rows], i) for i in range(n)]
an = [avg_at([base(r[2]) for r in rows], i) for i in range(n)]
print(f"{len(rows)} emisores, caída: índice de precio {min(dd(ap)) * 100:.1f}%,"
      f" índice de VL {min(dd(an)) * 100:.1f}%")


def chg(a, i):
    if a[i] is None or a[i - 1] is None or not a[i - 1]:
        return None
    return a[i] / a[i - 1] - 1


for k in range(5):
    x, y = [], []
    for _, px, nav in rows:
        for i in range(1, n - k):
            dp, dn = chg(px, i), chg(nav, i + k)
            if dp is not None and dn is not None:
                x.append(dp)
                y.append(dn)
    print(f"{k} trim. después, corr. {st.correlation(x, y):.3f} (pares {len(x)})")
