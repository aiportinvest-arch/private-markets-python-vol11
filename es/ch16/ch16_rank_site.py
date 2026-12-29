"""Capítulo 16: traslada bdcStats de la pantalla de ranking (rankView)
a capital privado (índice de precio) y crédito (NAV por acción)."""
import json
import os
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de ch16/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
load = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
M, S = load("market.json"), load("series.json")
Q = S["quarters_fin"]


def ok(v):
    return v is not None


def bdc_stats(src, cut=10**9, loose=False):
    out = []
    for tk, nav in src.items():
        idx = [i for i, v in enumerate(nav) if ok(v) and i <= cut]
        if len(idx) < (5 if loose else 8):
            continue
        navs = [nav[i] for i in idx]
        pk, dd = float("-inf"), []
        for v in navs:
            pk = max(pk, v)
            dd.append(v / pk - 1)
        ch = [navs[k] / navs[k - 1] - 1 for k in range(1, len(idx))
              if idx[k] == idx[k - 1] + 1]
        n = idx[-1] - idx[0]
        cagr = (navs[-1] / navs[0]) ** (4 / n) - 1 if n > 0 else None
        vol = st.stdev(ch) * 2 if len(ch) >= (4 if loose else 6) else None
        out.append(dict(tk=tk, cagr=cagr, vol=vol, maxdd=min(dd),
                        curdd=dd[-1], n=len(idx)))
    return out


def ratio(b):
    return b["cagr"] / b["vol"] if b["vol"] else None


ccy = lambda tk: M["ccy"].get(tk) or "USD"      # igual que ccyOf de pages.js
pe = {tk: M["qidx"][tk] for tk in M["uni"]["pe"]["tk"]}
B = sorted(bdc_stats(pe), key=lambda b: -b["cagr"])
print(f"Capital privado: {len(B)} emisores, {Q[0]}-{Q[-1]}, precio")
print(" N.º  Símbolo    Mon.   Cambio    Vol.    Caída  Razón")
for r, b in enumerate(B, 1):
    print(f" {r:3d}  {b['tk']:<10} {ccy(b['tk']):<4}"
          f" {b['cagr']*100:+6.1f}% {b['vol']*100:6.1f}%"
          f" {b['maxdd']*100:7.1f}%  {ratio(b):5.2f}")
for k in ("cagr", "vol", "maxdd"):
    v = [b[k] * 100 for b in B]
    print(f" {k:<6} rango {min(v):6.1f}% a {max(v):6.1f}%")
top = sorted(B, key=lambda b: -ratio(b))[:3]
print(" 3 primeros por razón:", ", ".join(f"{b['tk']} {ratio(b):.2f}" for b in top))

# el primer cuadro (off = 8 -> 2024Q1) se recalcula con el criterio loose
for c in (8, 12):
    E = sorted(bdc_stats(pe, c, True), key=lambda b: -b["cagr"])
    gone = sorted(set(pe) - {b["tk"] for b in E})
    print(f"\n{Q[c]} (loose): {len(E)} emisores, faltan {gone}")
    print("  3 primeros:", ", ".join(f"{b['tk']} {b['cagr']*100:+.1f}%"
                                for b in E[:3]))

# tres primeros de la vista superpuesta (cmpView): correlación trimestral
g = {t: [b / a - 1 if a and b else None for a, b in zip(v, v[1:])]
     for t, v in pe.items()}
for a, b in (("KKR", "BX"), ("KKR", "APO"), ("BX", "APO")):
    p = [(x, y) for x, y in zip(g[a], g[b]) if ok(x) and ok(y)]
    r = st.correlation([x for x, _ in p], [y for _, y in p])
    print(f"{a}-{b} correlación {r:.2f} (n={len(p)})")

# las dos medidas de deuda de la ficha: mgr.json y dart.json
r = next(x for x in load("mgr.json")["listed"] if x["t"] == "KKR")
a, li, eq = (r[k]["v"] / 1e9 for k in ("assets", "liab", "equity"))
de = load("dart.json")["corps"]["KKR"]["de"][-1]
print(f"KKR pasivo/act. {li / a:.0%}, pasivo/cap. {li / eq:.2f}x"
      f" (ficha {de:.2f}x),\nni uno ni otro {(a - li - eq) / a:.0%}")

# ranking por ingreso neto de inversión (bdcRaceView): / activos, anualizado
ni = {t: d["nii"][-1] * 4 / d["assets"][-1] * 100
      for t, d in S["bdc"].items() if ok(d["nii"][-1]) and d["assets"][-1]}
top = sorted(ni.items(), key=lambda x: -x[1])
print(f"\n{Q[-1]} ing. neto inv. / activos (anualizado): {len(ni)} BDC")
print("  3 primeros", ", ".join(f"{t} {v:.1f}%" for t, v in top[:3]),
      f"\n  último {top[-1][0]} {top[-1][1]:.1f}%")

# crédito: NAV por acción y el índice de precio de fin de trimestre de los 20
nav = {tk: d["nav"] for tk, d in S["bdc"].items()}
px = {tk: M["qidx"][tk] for tk in nav}
vn = [b["vol"] for b in bdc_stats(nav)]
vp = [b["vol"] for b in bdc_stats(px)]
mn, mp = st.median(vn) * 100, st.median(vp) * 100
print(f"\n{len(vn)} BDC, volatilidad mediana: NAV por acción {mn:.1f}%,"
      f"\n  índice de precio {mp:.1f}% (múltiplo {mp / mn:.1f})")
dn = [b["maxdd"] for b in bdc_stats(nav)]
dp = [b["maxdd"] for b in bdc_stats(px)]
print(f"Caída máxima mediana: NAV por acción {st.median(dn)*100:.1f}%,"
      f"\n  índice de precio {st.median(dp)*100:.1f}%")
