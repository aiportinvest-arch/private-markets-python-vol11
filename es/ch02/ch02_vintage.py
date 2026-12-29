"""Capítulo 2: con las medianas por añada de perf.json comprueba que
los fondos más nuevos han devuelto menos. Solo estadísticas derivadas (cuantiles)."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch02/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
P = json.loads((ROOT / "data" / "perf.json").read_text(encoding="utf-8"))
print("al", P["asof"], " muestra mínima", P["min_n"])


def med(b, m):
    return None if b[m] is None else b[m][1]          # centro de [p25, p50, p75]


def f(v, d=2):
    return " vacío" if v is None else f"{v:6.{d}f}"


for src in ("calpers", "calstrs"):
    st = P["src"][src]["cls"]["buyout"]
    print(f"\n{src} / buyout (total {st['n']} fondos)")
    print("  añada        n    DPI   TVPI  TVPI-DPI")
    for b in st["by_vintage"]:
        dpi, tv = med(b, "dpi"), med(b, "tvpi")
        gap = None if dpi is None or tv is None else tv - dpi
        print(f"  {b['b']:9s} {b['n']:4d} {f(dpi)} {f(tv)} {f(gap)}")

# mediana de DPI: añadas hasta 2020 (mature) y total
print("\nMediana de DPI, total y hasta 2020 (mature)")
for src in ("calpers", "calstrs"):
    st = P["src"][src]["cls"]["buyout"]
    a, m = st["dpi"], st["mature"]["dpi"]
    print(f"  {src:8s} total n={st['n']:3d} DPI {a[1]:.3f}"
          f" | mature n={st['mature']['n']:3d} DPI {m[1]:.3f}")
