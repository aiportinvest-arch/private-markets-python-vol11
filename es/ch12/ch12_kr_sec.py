"""Capítulo 12: relee el recuento coreano de sociedades secundarias (kr.json)
y comprueba el peso anual de la tabla y la lista de objetivos."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch12/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
KR = json.loads((ROOT / "data/kr.json").read_text(encoding="utf-8"))
V, F = KR["vt"], KR["fof"]

print("datos de sociedades al", V["asof"], "/ fondo de fondos al", F["asof"])
print("sociedades", V["n"], "con objetivo secundario", V["sec_total"], "",
      f"comprometido {V['sec_amt_total']:.3f} billones KRW")
print("año  total secundar.  por núm. por monto")
for y, c, s, a, sa in zip(V["years"], V["count"], V["sec_count"],
                          V["amt"], V["sec_amt"]):
    if int(y) >= 2020:
        print(f"{y} {c:>5} {s:>8} {s / c * 100:8.1f}% {sa / a * 100:8.1f}%")

last = V["years"][-1]
print(f"{last} es un año parcial, solo hasta {V['asof']}")
# despejar el total de sociedades a partir de 15.0%
y = V["years"].index("2024")
print("2024: secundarias", V["sec_count"][y], "÷ 0.150 =",
      round(V["sec_count"][y] / 0.150), "/ total real", V["count"][y])

print("clases de objetivo (top 8: número, billones KRW):")
for name, n, amt in V["purpose"]:
    print(f"  {name:<10} {n:>5} {amt:7.3f}")
like = [p for p in V["purpose"] if p[0] in ("테일엔드", "LP지분유동화")]
print("objetivos cercanos a secundarios pero aparte:",
      ", ".join(f"{p[0]} {p[1]}" for p in like),
      "→ sumados", V["sec_total"] + sum(p[1] for p in like))
print("gestoras con más sociedades secundarias (top 3):",
      ", ".join(f"{g} {k}" for g, k in V["sec_gp"][:3]))
g = sum(k for _, k in V["sec_gp"])
print(f"las 10 primeras tienen {g} sociedades = del total secundario"
      f" {g / V['sec_total'] * 100:.1f}%")
