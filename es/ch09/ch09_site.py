# ch09_site.py - Capítulo 9: recalcula las medidas de estructura de la
# pestaña de cobertura desde pf.json, extra.json y perf.json del sitio.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch09/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
pf, ex, perf = J("pf.json"), J("extra.json"), J("perf.json")
Q, T = pf["quarters"], pf["types"]
PFK = ["pe", "vc", "hf", "re", "abs", "oth"]          # PFK de pages.js
last_ = lambda a: next((x for x in reversed(a) if x is not None), None)

hf = T["hf"]
print(f"[Form PF {Q[0]}~{Q[-1]}, {len(Q)} trimestres]")
print(f"  cobertura {hf['n'][-1]:,.0f} fondos, bruto {hf['gav'][-1]:,.0f}B, "
      f"neto {hf['nav'][-1]:,.0f}B, deuda {hf['borrow_pct'][-1]*100:.1f}%")

# 1) Frase de la pantalla de deuda (lev.c): cobertura y capital privado
a, b = last_(hf["borrow_pct"]), last_(T["pe"]["borrow_pct"])
print(f"  lev.c → cobertura {a*100:.0f}%, capital privado {b*100:.0f}%")

# 2) Barras de liquidez (drawLg): bruto ÷ neto, último trimestre
lg = sorted(((k, last_(T[k]["gav"]) / last_(T[k]["nav"])) for k in PFK),
            key=lambda x: -x[1])
print("  bruto÷neto:", ", ".join(f"{k} {v:.2f}x" for k, v in lg))
i0 = Q.index("2013Q1")
print(f"  cobertura {Q[i0]} {hf['gav'][i0] / hf['nav'][i0]:.2f}x → "
      f"{Q[-1]} {hf['gav'][-1] / hf['nav'][-1]:.2f}x")

# 3) Concentración en los mayores (tabla 6.3)
for k, v in pf["hf_top_nav_share"].items():
    print(f"  {k:8s} {Q[0]} {v[0]*100:5.1f}% → {Q[-1]} {v[-1]*100:5.1f}%")

# 4) Múltiplo y tasa anual: con 12 años o con los trimestres reales
yrs = (len(Q) - 1) / 4
for k in ("hf", "pe"):
    m = T[k]["nav"][-1] / T[k]["nav"][0]
    print(f"  {k} patrimonio x{m:.2f}, anual (12 años)",
          f"{(m**(1/12)-1)*100:.1f}%, anual ({yrs:.2f} años)",
          f"{(m**(1/yrs)-1)*100:.1f}%")

# 5) Derivados (tabla 5.3, % del neto) y constitución (Form D, 4 trim.)
d = ex["deriv_pct"]
print(f"  derivados/neto, cobertura {d['quarters'][0]} {d['hf'][0]*100:.0f}% → "
      f"{d['quarters'][-1]} {d['hf'][-1]*100:.0f}%,",
      f"capital privado {d['pe'][-1]*100:.1f}%")
dm = ex["dom"]["hf"]
qd = ex["dom"]["quarters"]
print(f"  Lugar de constitución ({qd[0]}~{qd[-1]}, {dm['total']:,}):")
print("   ", ", ".join(f"{n} {c / dm['total'] * 100:.1f}%"
                    for n, c in dm["top"][:3]))

# 6) ¿Hay una casilla de cobertura en la tabla de rendimiento?
print("  casillas de perf.json:", list(perf["src"]["calpers"]["cls"]))
