"""Chapter 2: use median DPI/TVPI by vintage group in perf.json to check that
newer funds have returned less cash. Derived statistics only (quantiles)."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch02/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
P = json.loads((ROOT / "data" / "perf.json").read_text(encoding="utf-8"))
print("as of", P["asof"], " minimum sample", P["min_n"])


def med(b, m):
    return None if b[m] is None else b[m][1]          # middle of [p25, p50, p75]


def f(v, d=2):
    return " blank" if v is None else f"{v:6.{d}f}"


for src in ("calpers", "calstrs"):
    st = P["src"][src]["cls"]["buyout"]
    print(f"\n{src} / buyout (all {st['n']} funds)")
    print("  vintage      n    DPI   TVPI  TVPI-DPI")
    for b in st["by_vintage"]:
        dpi, tv = med(b, "dpi"), med(b, "tvpi")
        gap = None if dpi is None or tv is None else tv - dpi
        print(f"  {b['b']:9s} {b['n']:4d} {f(dpi)} {f(tv)} {f(gap)}")

# DPI median: vintages up to 2020 (mature) vs all
print("\nDPI median, all vs up to 2020 (mature)")
for src in ("calpers", "calstrs"):
    st = P["src"][src]["cls"]["buyout"]
    a, m = st["dpi"], st["mature"]["dpi"]
    print(f"  {src:8s} all n={st['n']:3d} DPI {a[1]:.3f}"
          f" | mature n={st['mature']['n']:3d} DPI {m[1]:.3f}")
