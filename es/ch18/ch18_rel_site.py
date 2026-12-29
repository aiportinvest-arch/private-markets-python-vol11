"""Capítulo 18: recalcula las vistas de relación (correlación,
concentración, macro) con datos del sitio. corrf también corre en node."""
import json, os, shutil, subprocess, sys
import statistics as st
from itertools import combinations
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de ch18/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
load = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
M, S, P = load("market.json"), load("series.json"), load("pf.json")
ok = lambda v: v is not None
chg = lambda a: [a[i] / a[i - 1] - 1 if i and ok(a[i]) and ok(a[i - 1])
                 and a[i - 1] else None for i in range(len(a))]


def corrf(a, b):                    # la misma regla que corrf de pages.js
    p = [(x, y) for x, y in zip(a, b) if ok(x) and ok(y)]
    if len(p) < min(8, max(5, int(len(a) * .7))):
        return None
    ma, mb = st.mean(x for x, _ in p), st.mean(y for _, y in p)
    sab = sum((x - ma) * (y - mb) for x, y in p)
    sa = sum((x - ma) ** 2 for x, _ in p)
    sb = sum((y - mb) ** 2 for _, y in p)
    return sab / (sa * sb) ** .5 if sa and sb else None


def matrix(series, W):              # última ventana (final de la barra)
    w = {k: v[-W:] for k, v in series.items()}
    return {(a, b): corrf(w[a], w[b]) for a, b in combinations(w, 2)}


def report(lab, series, W):
    m = matrix(series, W)
    v = [x for x in m.values() if ok(x)]
    best = max((x, k) for k, x in m.items() if ok(x))
    print(f"{lab}: ventana {W}, {len(m)} celdas, {len(m) - len(v)} vacías,"
          f"\n  media {st.mean(v):.2f}, máx. {'-'.join(best[1])} {best[0]:.2f}")
    return m


pe = {t: chg(M["qidx"][t]) for t in M["uni"]["pe"]["tk"]}
m_pe = report("Capital privado, gestoras", pe, 8)
report("Crédito, NAV de BDC", {t: chg(d["nav"])
                             for t, d in S["bdc"].items()}, 8)
NM = {"pe": "Cap. privado", "vc": "Cap. riesgo", "hf": "Cobertura", "re": "Inmobiliario",
      "abs": "Titulizados", "oth": "Otros privados"}
ty = {NM[k]: chg(P["types"][k]["nav"]) for k in NM}
m_ty = report(f"Entre tipos (desde {P['quarters'][-20]})", ty, 20)
print("  Cobertura frente a:\n   ", ",\n    ".join(
    f"{b if a == 'Cobertura' else a} {v:+.2f}" for (a, b), v in m_ty.items()
    if 'Cobertura' in (a, b)))

L = lambda a: next(v for v in reversed(a) if ok(v))
items = {"credit": [L(d["assets"]) for d in S["bdc"].values()],
         "pe": [r["assets"]["v"] / 1e9 for r in load("mgr.json")["listed"]
                if r.get("assets")],
         "vc": [c for _, c in load("kr.json")["fof"]["gp_top"]]}
for k, x in items.items():
    hhi = sum((v / sum(x)) ** 2 for v in x)
    print(f"HHI {k:<6} {len(x):2d}: {hhi * 10000:5.0f} pts,"
          f" efectivos {1 / hhi:4.1f}, máx. {max(x) / sum(x):.0%}")

d = lambda k: [0] + [b / a - 1 for a, b in zip(M["idx"][k], M["idx"][k][1:])]
for u in ("pe", "credit", "vc", "real"):    # sin huecos: igual que corrXY
    key, etf = M["uni"][u]["key"], M["uni"][u]["etf"]
    r = [corrf(d(key), d(z)) for z in ("SPX", "GOLD")]
    r.append(corrf(d(key), M["d10"]))
    print(f"macro {u:<6} {key:<4} S&P {r[0]:.2f}  oro {r[1]:.2f}"
          f"  10a {r[2]:+.2f}  ({len(M['days'])} días)")

usd = [t for t in M["uni"]["pe"]["tk"] if (M["ccy"].get(t) or "USD") == "USD"]


def avg_chg(tks):                   # syncView: media si hay la mitad
    out = [None]
    for i in range(1, len(M["quarters"])):
        v = [x for x in (chg(M["qidx"][t])[i] for t in tks) if ok(x)]
        out.append(st.mean(v) if len(v) >= -(-len(tks) // 2) else None)
    return out


cp, cb = avg_chg(usd), avg_chg(M["uni"]["credit"]["tk"])
pair = lambda a, b: [(x, y) for x, y in zip(a, b) if ok(x) and ok(y)]
roll = {M["quarters"][i]: st.correlation(*zip(*pair(cp[i - 7:i + 1],
                                                     cb[i - 7:i + 1])))
        for i in range(8, len(cp))}
lo = min(roll, key=roll.get)
print(f"Sincronía: {len(usd)} gestoras EE. UU. y 20 BDC, total"
      f" {st.correlation(*zip(*pair(cp, cb))):.2f}")
print(f"  {len(roll)} ventanas 8t: inicio {roll[min(roll)]:.2f},"
      f" mín. {roll[lo]:.2f}({lo}), final {roll[max(roll)]:.2f}")

node = shutil.which("node")
js = [s.strip() for s in (ROOT / "app/pages.js").read_text(
    encoding="utf-8").splitlines() if s.lstrip().startswith(
    ("const corrf", "const mean", "const NN"))]
if node and len(js) == 3:
    a, b = pe["KKR"][-8:], pe["BX"][-8:]
    code = "\n".join(js) + f"\nconsole.log(corrf({json.dumps(a)},"
    code += f"{json.dumps(b)}))"
    o = subprocess.run([node, "-e", code], capture_output=True,
                       text=True).stdout
    print(f"node KKR-BX: js {float(o):.6f}, py {corrf(a, b):.6f}")
