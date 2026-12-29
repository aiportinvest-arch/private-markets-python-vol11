"""Capítulo 10: pasa bdcStats de pages.js a Python y lo ejecuta con datos sintéticos.
Datos sintéticos (tres BDC inventadas), no nombres reales."""
import math
import statistics

# 12 trimestres; None es un trimestre sin presentación
Q = [f"{y}Q{q}" for y in (2023, 2024, 2025) for q in (1, 2, 3, 4)]
SRC = {
    "A": [10.0, 10.1, 10.2, 10.1, 10.2, 10.3, 10.1, 10.0,
          10.2, 10.3, 10.4, 10.3],
    "B": [12.0, 11.8, 11.3, 10.6, None, None, 9.6, 10.4,
          11.0, 11.4, 11.6, 11.5],
    "C": [9.0, 9.1, None, None, 9.2, None, None, 9.0,
          None, 9.1, None, 9.2],
}


def bdc_stats(src, cut=math.inf, loose=False):
    out = []
    for tk, nav in src.items():
        idx = [i for i, v in enumerate(nav) if v is not None and i <= cut]
        if len(idx) < (5 if loose else 8):
            out.append({"tk": tk, "n": len(idx), "skip": True})
            continue
        navs = [nav[i] for i in idx]
        pk, dd = -math.inf, []
        for v in navs:
            pk = max(pk, v)
            dd.append(v / pk - 1)
        # solo cambios entre trimestres contiguos
        ch = [navs[k] / navs[k - 1] - 1 for k in range(1, len(idx))
              if idx[k] == idx[k - 1] + 1]
        n = idx[-1] - idx[0]
        cagr = (navs[-1] / navs[0]) ** (4 / n) - 1 if n > 0 else None
        need = 4 if loose else 6
        vol = statistics.stdev(ch) * 2 if len(ch) >= need else None
        out.append({"tk": tk, "n": len(idx), "skip": False,
                    "maxdd": min(dd), "curdd": dd[-1],
                    "worst": min(ch) if ch else None, "vol": vol,
                    "cagr": cagr, "nch": len(ch)})
    return out


def pct(v):
    return "   -   " if v is None else f"{v * 100:+6.1f}%"


print("Sintético: 3 BDC inventadas, trimestres", Q[0], "~", Q[-1])
print("emisor trim camb   caídaMáx    actual     peor      vol    anual")
for r in bdc_stats(SRC):
    if r["skip"]:
        print(f"{r['tk']:>3} {r['n']:>6}  (menos de 8 trimestres, excluida)")
        continue
    print(f"{r['tk']:>3} {r['n']:>6} {r['nch']:>6} {pct(r['maxdd'])} "
          f"{pct(r['curdd'])} {pct(r['worst'])} {pct(r['vol'])} "
          f"{pct(r['cagr'])}")

# qué pasa con el peor trimestre de B si se mezclan saltos sobre huecos
b = [v for v in SRC["B"] if v is not None]
mixed = [b[k] / b[k - 1] - 1 for k in range(1, len(b))]
print("B: peor trimestre, solo contiguos",
      pct(bdc_stats(SRC)[1]["worst"]).strip())
print("B: peor trimestre saltando huecos", pct(min(mixed)).strip(),
      "/ mayor subida", pct(max(mixed)).strip())

