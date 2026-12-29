# ch08_site.py - tras el capítulo 7, recupera las cifras de la pestaña de
# capital riesgo (cap. 8) desde formd, perf, kr y maturity (JSON) y
# comprueba que los pesos por etapa (stage_share) sumen 100% cada año.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch08/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
fd, perf = J("formd.json"), J("perf.json")
kr, mat = J("kr.json"), J("maturity.json")

# 1) Form D, 4 trimestres: número y venta media (suma ÷ presentaciones)
avg = {}
for k in ("vc", "pe", "hf"):
    c = fd["cls"][k]; n4, s4 = sum(c["n"][-4:]), sum(c["sold"][-4:])
    avg[k] = s4 / n4 * 1000
    print(f"[Form D {fd['quarters'][-4]}~{fd['asof']}] {k}: {n4:,} presentac., "
          f"suma {s4:.1f}B, media {avg[k]:.2f}M USD")
print(f"  venta media PE ÷ VC = {avg['pe'] / avg['vc']:.1f}x")

# 2) Pensiones, VC: filas n, fondos con TIR n_irr y grupos de añada
for s in ("calpers", "calstrs"):
    st = perf["src"][s]["cls"]["vc"]; mt = st["mature"]
    print(f"[{s} vc] n={st['n']} n_irr={st['n_irr']} IRR={st['irr']}")
    print(f"   DPI={st['dpi']}")
    print(f"   maduros n={mt['n']} IRR={mt['irr']}")
    print(f"   maduros DPI={mt['dpi']}")
    print("   n por grupo de añada:", " ".join(f"{b['b']}:{b['n']}"
                                   for b in st["by_vintage"]))

# 3) Pesos por etapa: suma anual e inicial, primer año -> último
S = kr["stage_share"]; Y = S["years"]
sums = [round(a + b + c, 1) for a, b, c in zip(S["early"], S["mid"], S["late"])]
print(f"[pesos por etapa {Y[0]}~{Y[-1]}] suma anual",
      f"mín. {min(sums)}, máx. {max(sums)}")
for k in ("early", "mid", "late"):
    a = S[k]
    print(f"  {k:5s} {Y[0]} {a[0]:5.1f}% → {Y[-1]} {a[-1]:5.1f}% "
          f"(d = {a[-1] - a[0]:+.1f}pp)")

# 4) Sociedades de capital riesgo de Corea y subfondos
vt, fof = kr["vt"], kr["fof"]
print(f"[sociedades {vt['asof']}] {vt['n']:,},",
      f"tamaño total {sum(vt['amt']):.1f} bill. KRW")
yc = zip(vt["years"][-5:], vt["count"][-5:])
print("  últimos cinco años de registro:", " ".join(f"{y}:{c}" for y, c in yc))
print(f"[subfondos] {fof['n']:,}, gestoras líderes {fof['gp_n']}")
print("  primeras 3:", [f"{g} {c}" for g, c in fof["gp_top"][:3]])

# 5) Vencimientos: el año con más fondos y el año con más dinero
iy = max(range(len(mat["n"])), key=lambda i: mat["n"][i])
ia = max(range(len(mat["amt"])), key=lambda i: mat["amt"][i])
print(f"[vencimiento {mat['asof']}] de {mat['total']:,}, con año "
      f"{sum(mat['n']):,}")
print(f"  más fondos: {mat['years'][iy]} ({mat['n'][iy]}), "
      f"más dinero: {mat['years'][ia]} ({mat['amt'][ia]:.1f} bill. KRW)")
print("  vencen en 2026-2028:", sum(mat["n"][1:4]))
