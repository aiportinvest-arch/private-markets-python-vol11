# ch07_site.py - Chapter 7: pull the private equity tab's numbers back out of
# the site data (perf.json, pf.json, formd.json, kr.json), then lift pens_cls
# unchanged out of build_data.py and classify a few fund names with it.
import ast, json, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch07/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
pf, fd, perf, kr = J("pf.json"), J("formd.json"), J("perf.json"), J("kr.json")

# 1) Form PF: funds, net assets, borrowing, share of the six-type total
T = pf["types"]; six = ["pe", "vc", "hf", "re", "abs", "oth"]
pe = T["pe"]; tot6 = sum(T[k]["nav"][-1] for k in six)
print(f"[Form PF {pf['asof']}] private equity {pe['n'][-1]:,.0f} funds, "
      f"net {pe['nav'][-1]:,.0f}B, gross {pe['gav'][-1]:,.0f}B")
print(f"  borrowing {pe['borrow_pct'][-1]*100:.1f}%, "
      f"{pe['nav'][-1]/tot6*100:.1f}% of six-type net assets")
m = pe["nav"][-1] / pe["nav"][0]
print(f"  {pf['quarters'][0]}→{pf['asof']} net assets x{m:.2f}")

# 2) Form D: first filings, average amount sold over the last 4 quarters
c = fd["cls"]["pe"]
n4, s4 = sum(c["n"][-4:]), sum(c["sold"][-4:])
print(f"[Form D {fd['asof']}] first filings {c['n'][-1]:,}, "
      f"last 4 quarters {n4:,}, average ${s4/n4*1000:.1f}M")

# 3) Pension tables: quartiles by type (all and mature)
for s in ("calpers", "calstrs"):
    for k in ("buyout", "growth", "all"):
        st = perf["src"][s]["cls"][k]; mt = st["mature"]
        print(f"[{s} {k}] n={st['n']} n_irr={st['n_irr']}"
              f" IRR={st['irr']}")
        print(f"   mature n={mt['n']} IRR={mt['irr']}")

# 4) Korean PEF net assets, one-year change (month end)
a = kr["nav"]["private"]["PEF"]
print(f"[FSC Korea {kr['nav']['asof']}] PEF KRW {a[-1]:.3f}tn, "
      f"12m ago {a[-13]:.3f}tn, change {(a[-1]/a[-13]-1)*100:.1f}%")

# 5) Lift the regexes and pens_cls out of build_data.py and run them
src = (ROOT / "pipeline" / "build_data.py").read_text(encoding="utf-8")
want = {"SEC_RE", "CRED_RE", "REAL_RE", "VC_RE", "GROW_RE", "pens_cls"}
keep = []
for node in ast.parse(src).body:
    names = {getattr(t, "id", None) for t in getattr(node, "targets", [])}
    if names & want or getattr(node, "name", None) in want:
        keep.append(ast.get_source_segment(src, node))
ns = {"re": re}
exec("\n".join(keep), ns)
print("definitions lifted:", len(keep))
for n in ["Alpha Capital Partners VII", "Beta Growth Equity Fund III",
          "Gamma Credit Opportunities II", "Delta Energy Partners IV",
          "Epsilon Secondary Fund", "Zeta Growth Credit Fund",
          "Eta Ventures Growth II", "Theta Infrastructure Partners"]:
    print(f"  {n:32s} → {ns['pens_cls'](n)}")
