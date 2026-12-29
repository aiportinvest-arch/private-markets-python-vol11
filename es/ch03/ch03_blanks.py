"""Capítulo 3: reaplica la regla de vacíos de build_data.py (MINN = 5, q3) y
cuenta cuántas de las 72 celdas de añada de perf.json están vacías y por qué."""
import json
import os
import sys
from pathlib import Path

MINN = 5


def pct(a, p):                                   # igual que build_data.py:29-31
    a = sorted(a)
    k = (len(a) - 1) * p
    f = int(k)
    c = min(f + 1, len(a) - 1)
    return a[f] + (a[c] - a[f]) * (k - f)


def q3(a):                                       # build_data.py:32-33
    if len(a) < MINN:
        return None
    return [round(pct(a, .25), 3), round(pct(a, .5), 3), round(pct(a, .75), 3)]


print("q3([3, 8, 12, 15, 30]) =", q3([3, 8, 12, 15, 30]))
print("q3([3, 8, 12, 15])     =", q3([3, 8, 12, 15]))
print("q3([1, 2, 3, 4, 100])  =", q3([1, 2, 3, 4, 100]), "<- el grande queda fuera")

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch03/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
P = json.loads((ROOT / "data" / "perf.json").read_text(encoding="utf-8"))
CLS = ["buyout", "growth", "vc", "credit", "real", "sec"]
cells = [(s, c, b) for s in ("calpers", "calstrs") for c in CLS
         for b in P["src"][s]["cls"][c]["by_vintage"]]
print(f"\n{len(cells)} celdas de añada = 2 fuentes x {len(CLS)} clases x"
      f" {len(P['buckets'])} grupos")
for m in ("irr", "tvpi", "dpi"):
    blank = [x for x in cells if x[2][m] is None]
    small = sum(1 for x in blank if x[2]["n"] < MINN)
    print(f"  {m:4s}: vacías {len(blank):2d} ({len(blank) / len(cells):.1%})"
          f" = <5 fondos {small} + 5 o más pero vacía {len(blank) - small}")

print("\nceldas con 5+ fondos que aun así están vacías (por medida)")
for s, c, b in cells:
    miss = [m for m in ("irr", "tvpi", "dpi") if b[m] is None]
    if b["n"] >= MINN and miss:
        print(f"  {s:8s} {c:7s} {b['b']:8s} n={b['n']:3d}  vacías {miss}")

print("\npor clase (6 grupos x 2 fuentes = 12 celdas; TVPI vacías)")
for c in CLS:
    k = sum(1 for s, cc, b in cells if cc == c and b["tvpi"] is None)
    tot = sum(P["src"][s]["cls"][c]["n"] for s in ("calpers", "calstrs"))
    print(f"  {c:7s} vacías {k:2d}/12  fondos {tot:3d}")
