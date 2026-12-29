"""Capítulo 10: cuenta si el filtro de 80 a 100 días deja vacío el T4,
y sigue el relleno "anual - (T1..T3)" de build_pik.py con cifras sintéticas."""
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch10/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
S = json.loads((ROOT / "data/series.json").read_text(encoding="utf-8"))
Q = S["quarters_fin"]

# 1) celdas con valor por trimestre del año (20 BDC)
for key in ("nav", "nii", "div"):
    c, tot = Counter(), Counter()
    for d in S["bdc"].values():
        for q, v in zip(Q, d[key]):
            tot[q[-2:]] += 1
            c[q[-2:]] += v is not None
    print(f"{key:>4}: " + "  ".join(f"{k} {c[k]}/{tot[k]}"
                                    for k in ("Q1", "Q2", "Q3", "Q4")))
# Celdas de ingreso neto: cifra = trimestre con valor, x = vacío
print("celdas de ingreso neto de inversión (desde 2022Q1):")
for t, d in S["bdc"].items():
    row = "".join("x" if v is None else q[-1] for q, v in zip(Q, d["nii"]))
    if row.replace("123x", "") != "123":
        print(f"  {t:<5} {row}")
print("  todos los demás: 123x123x123x123x123")
miss = [t for t, d in S["bdc"].items() if d["nii"][-1] is None]
print("último trimestre", Q[-1], "sin ingreso neto:", ", ".join(miss))

# 2) ¿la tabla (ingreso anualizado/patrimonio) alinea las dos fechas?
MG = json.loads((ROOT / "data/mgr.json").read_text(encoding="utf-8"))
for r in MG["bdc"]:
    n, e = r["nii_q"], r["equity"]
    if not n or not e or n["d"] != e["d"]:
        print(f"  {r['t']:<5} ingreso {n['d'] if n else 'sin dato'}"
              f" / patrimonio {e['d'] if e else 'sin dato'} → {r['nii_roe']}")

# 3) se genera pik.json, ¿pero lo lee algún código de pantalla?
pages = (ROOT / "app/pages.js").read_text(encoding="utf-8")
pik = json.loads((ROOT / "data/pik.json").read_text(encoding="utf-8"))
print("emisores en pik.json", len(pik["pik"]),
      "/ apariciones de 'pik' en pages.js", pages.count("pik"))

# 4) sintético: el relleno del T4 en build_pik.flows
#    T1-T3 son trimestres reportados; el T4 es el anual menos esos.
qv = {"2024Q1": 100.0, "2024Q2": 104.0, "2024Q3": 107.0}
av = {"2024": 420.0}
st = {}
for q in (1, 2, 3, 4):
    lab = f"2024Q{q}"
    if lab in qv:
        st[lab] = qv[lab]
    elif q == 4 and all(f"2024Q{k}" in qv for k in (1, 2, 3)):
        st[lab] = av["2024"] - sum(qv[f"2024Q{k}"] for k in (1, 2, 3))
print("sintético: T4 rellenado", st["2024Q4"])
# El T2 se corrigió pero la celda conserva el primer valor
qv_old = dict(qv, **{"2024Q2": 98.0})
q4_bad = av["2024"] - sum(qv_old[f"2024Q{k}"] for k in (1, 2, 3))
print("sintético: con el T2 antiguo, el T4 es", q4_bad,
      f"(diferencia {q4_bad - st['2024Q4']:+.1f}, toda en el T4)")
