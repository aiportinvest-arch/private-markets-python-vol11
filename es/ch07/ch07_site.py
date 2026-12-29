# ch07_site.py - Capítulo 7: recupera las cifras de la pestaña de capital
# privado desde los datos del sitio (perf, pf, formd, kr) y toma pens_cls
# tal cual de build_data.py para clasificar algunos nombres de fondos.
import ast, json, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch07/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
pf, fd, perf, kr = J("pf.json"), J("formd.json"), J("perf.json"), J("kr.json")

# 1) Form PF: fondos, patrimonio, deuda y peso en la suma de seis tipos
T = pf["types"]; six = ["pe", "vc", "hf", "re", "abs", "oth"]
pe = T["pe"]; tot6 = sum(T[k]["nav"][-1] for k in six)
print(f"[Form PF {pf['asof']}] capital privado {pe['n'][-1]:,.0f} fondos, "
      f"neto {pe['nav'][-1]:,.0f}B, bruto {pe['gav'][-1]:,.0f}B")
print(f"  endeudamiento {pe['borrow_pct'][-1]*100:.1f}%, "
      f"{pe['nav'][-1]/tot6*100:.1f}% del patrimonio de seis tipos")
m = pe["nav"][-1] / pe["nav"][0]
print(f"  {pf['quarters'][0]}→{pf['asof']} patrimonio x{m:.2f}")

# 2) Form D: primeras presentaciones y venta media de 4 trimestres
c = fd["cls"]["pe"]
n4, s4 = sum(c["n"][-4:]), sum(c["sold"][-4:])
print(f"[Form D {fd['asof']}] primeras presentaciones {c['n'][-1]:,}, "
      f"últimos 4 trimestres {n4:,}, media {s4/n4*1000:.1f}M USD")

# 3) Tablas de pensiones: cuartiles por tipo (todos y maduros)
for s in ("calpers", "calstrs"):
    for k in ("buyout", "growth", "all"):
        st = perf["src"][s]["cls"][k]; mt = st["mature"]
        print(f"[{s} {k}] n={st['n']} n_irr={st['n_irr']}"
              f" IRR={st['irr']}")
        print(f"   maduros n={mt['n']} IRR={mt['irr']}")

# 4) Patrimonio de los PEF de Corea, cambio en un año (fin de mes)
a = kr["nav"]["private"]["PEF"]
print(f"[FSC Corea {kr['nav']['asof']}] PEF {a[-1]:.3f} bill. KRW, "
      f"hace 12 meses {a[-13]:.3f}, cambio {(a[-1]/a[-13]-1)*100:.1f}%")

# 5) Extrae las regex y pens_cls de build_data.py y las ejecuta
src = (ROOT / "pipeline" / "build_data.py").read_text(encoding="utf-8")
want = {"SEC_RE", "CRED_RE", "REAL_RE", "VC_RE", "GROW_RE", "pens_cls"}
keep = []
for node in ast.parse(src).body:
    names = {getattr(t, "id", None) for t in getattr(node, "targets", [])}
    if names & want or getattr(node, "name", None) in want:
        keep.append(ast.get_source_segment(src, node))
ns = {"re": re}
exec("\n".join(keep), ns)
print("definiciones extraídas:", len(keep))
for n in ["Alpha Capital Partners VII", "Beta Growth Equity Fund III",
          "Gamma Credit Opportunities II", "Delta Energy Partners IV",
          "Epsilon Secondary Fund", "Zeta Growth Credit Fund",
          "Eta Ventures Growth II", "Theta Infrastructure Partners"]:
    print(f"  {n:32s} → {ns['pens_cls'](n)}")
