"""Capítulo 15: recalcula «sensibilidad a tasas» y «crecimiento por régimen»
con data/series.json (tasa media trimestral de fondos) y data/pf.json."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea las salidas en ch15/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
rd = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
pf, S = rd("pf.json"), rd("series.json")
PFK = ["pe", "vc", "hf", "re", "abs", "oth"]
NAME = {"pe": "Capital privado", "vc": "Capital riesgo", "hf": "Cobertura",
        "re": "Inmobiliario", "abs": "Titulizados", "oth": "Otros privados"}
Q, dff = pf["quarters"], S["dff_q"]
assert S["quarters_pf"] == Q


def qoq(a):
    return [None if i == 0 or a[i] is None or not a[i - 1]
            else a[i] / a[i - 1] - 1 for i in range(len(a))]


def ols(xs, ys):                          # pages.js línea 638
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    b = sxy / sxx if sxx else 0
    r2 = sxy * sxy / (sxx * syy) if sxx and syy else 0
    return b, my - b * mx, r2


dd = [None] + [dff[i] - dff[i - 1] for i in range(1, len(dff))]
print(f"Trimestres {Q[0]}~{Q[-1]} ({len(Q)}), cambios de tasa "
      f"{sum(v is not None for v in dd)}")
print(f"Tasa media trimestral: inicial {dff[0]:.3f}%, final {dff[-1]:.3f}%")
xs = [x for x in dd if x is not None]
mx = sum(xs) / len(xs)
sdx = (sum((x - mx) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5
print(f"Desv. estándar del cambio trimestral {sdx:.2f} pp, "
      f"trimestres con |cambio|<0.1 pp: {sum(abs(x) < 0.1 for x in xs)}")
print()
print("tipo             pend.(pp/pp)  R²     n")
for k in PFK:
    g = qoq(pf["types"][k]["nav"])
    pts = [(dd[i], g[i] * 100) for i in range(len(Q))
           if g[i] is not None and dd[i] is not None]
    b, a, r2 = ols([p[0] for p in pts], [p[1] for p in pts])
    print(f"{NAME[k]:<15} {b:+10.2f}   {r2:6.2f}  {len(pts):5d}")

# regímenes: tasas ordenadas, cortes en 1/3 y 2/3 (pages.js 558-559)
v = sorted(x for x in dff if x is not None)
c1, c2 = v[len(v) // 3], v[len(v) * 2 // 3]
reg = [0 if x < c1 else 1 if x < c2 else 2 for x in dff]
print()
print(f"Cortes c1={c1:.3f}%, c2={c2:.3f}% (la pantalla usa 1 decimal)")
G = {k: qoq(pf["types"][k]["nav"]) for k in PFK}
cnt = [sum(1 for i, r in enumerate(reg) if r == j
           and any(G[k][i] is not None for k in PFK)) for j in range(3)]
print(f"Trimestres por régimen (con dato) baja {cnt[0]}, media {cnt[1]}, "
      f"alta {cnt[2]}")
print()
print("tipo             tasa baja     media      alta  (crec. trim. medio)")
for k in PFK:
    row = []
    for j in range(3):
        xs = [G[k][i] for i in range(len(Q))
              if reg[i] == j and G[k][i] is not None]
        row.append(sum(xs) / len(xs) if len(xs) >= 5 else None)
    print(f"{NAME[k]:<15}" + "".join(f"{x:10.1%}" for x in row))
print()
print("Capital privado por régimen sin su mayor trimestre")
g = G["pe"]
top = max(range(1, len(Q)), key=lambda i: g[i])
for j, nm in enumerate(["baja", "media", "alta"]):
    xs = [g[i] for i in range(1, len(Q)) if reg[i] == j and i != top]
    print(f"  {nm}: {sum(xs) / len(xs):.1%} (sin {Q[top]} "
          f"{g[top]:.1%}, régimen {reg[top]})")
print()
for j, nm in enumerate(["baja", "media", "alta"]):
    qs = [Q[i] for i in range(len(Q)) if reg[i] == j]
    runs, s = [], qs[0]
    for a, b in zip(qs, qs[1:] + [None]):
        if b is None or Q.index(b) != Q.index(a) + 1:
            runs.append(s if s == a else f"{s}~{a}")
            s = b
    print(f"{nm}: " + ", ".join(runs))
print("Trimestres cerca de un corte:")
for i in range(len(Q)):
    if abs(dff[i] - c1) < 0.03 or abs(dff[i] - c2) < 0.03:
        print(f"  {Q[i]} {dff[i]:.3f}% -> "
              f"{['baja', 'media', 'alta'][reg[i]]}")
