"""Chapter 17: port the name-risk views (volatility cone, name-specific risk,
time machine) to Python. quant and ols from pages.js also run in node."""
import json, os, shutil, subprocess, sys
import statistics as st
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the files in ch17/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
load = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
M, S = load("market.json"), load("series.json")
Q = S["quarters_fin"]
ok = lambda v: v is not None
chg = lambda a: [a[i] / a[i - 1] - 1 if i and ok(a[i]) and ok(a[i - 1])
                 else None for i in range(len(a))]

def quant(a, p):
    s = sorted(x for x in a if ok(x))
    k = (len(s) - 1) * p
    f, c = int(k), min(int(k) + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)

def ols(xs, ys):
    mx, my = st.mean(xs), st.mean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    return sxy / sxx, sxy * sxy / (sxx * syy)

def tab(name):                       # names by tab: only credit uses NAV/share
    if name == "credit":
        return {t: (d["nav"], d["div"]) for t, d in S["bdc"].items()}
    return {t: (M["qidx"][t], []) for t in M["uni"][name]["tk"]
            if sum(map(ok, M["qidx"][t])) >= 8}

pe = tab("pe")
W = [min(filter(ok, chg(a))) for a, _ in pe.values()]
V = [st.stdev(filter(ok, chg(a))) * 2 for a, _ in tab("credit").values()]
print(f"Worst quarter (PE tab) {max(W):.1%} to {min(W):.1%},"
      f"\nBDC NAV/share volatility {min(V):.1%} to {max(V):.1%}")
tk = next(iter(pe))                  # first choice on screen (B[0])
g = chg(pe[tk][0])
print(f"Volatility cone: {tk}, {sum(map(ok, g))} quarterly changes")
for w in (2, 4, 6, 8):
    v = [st.stdev(g[i - w:i]) * 2 for i in range(w, len(g) + 1)
         if all(map(ok, g[i - w:i]))]
    print(f"  {w}q, n={len(v):2d}: min {min(v):6.1%} med"
          f" {quant(v, .5):6.1%} max {max(v):6.1%} now {v[-1]:6.1%}")

G = {t: chg(a) for t, (a, _) in pe.items()}
rows = []
for t, gi in G.items():
    xs, ys = [], []
    for q, v in enumerate(gi):
        o = [G[u][q] for u in G if u != t and ok(G[u][q])]
        if ok(v) and len(o) >= min(10, len(G) - 2):
            xs.append(st.mean(o))
            ys.append(v)
    if len(xs) >= 8:
        b, r2 = ols(xs, ys)
        rows.append((1 - r2, t, b, len(xs)))
rows.sort(reverse=True)
print(f"Own share 1-R² (beta to the average), {len(rows)} names:")
for k in range(0, len(rows), 4):
    print("  " + ", ".join(f"{t} {i:.0%}({b:.2f})"
                           for i, t, b, _ in rows[k:k + 4]))

def path(nav, div, start):
    v, out = 100.0, []
    for i in range(len(Q)):
        if i <= start:
            out.append(100.0 if i == start else None)
            continue
        n0, n1 = nav[i - 1], nav[i]
        dv = div[i] if i < len(div) and ok(div[i]) else 0
        if not ok(n0) or not ok(n1) or not n0:
            out.append(None)
            continue
        v *= 1 + (n1 - n0 + dv) / n0
        out.append(v)
    return out

print(f"Time machine {Q[0]} → {Q[-1]} (basket = mean of paths)")
for name in ("credit", "pe", "vc", "hf", "real", "sec"):
    B = tab(name)
    P = [path(a, d, 0) for a, d in B.values()]
    need = min(10, len(B) - 1)
    last = [p[-1] for p in P if ok(p[-1])]
    one = P[0][-1] - 100
    print(f"  {name:<6} {len(B):2d} basket {st.mean(last) - 100:+6.1f}%"
          f" (min {need}) 1st {next(iter(B))} {one:+6.1f}%")
D = [d for _, d in tab("credit").values()]
none = sum(v is None for d in D for v in d)
print(f"  {sum(map(len, D))} BDC dividend cells, {none} empty (taken as 0),")
print(f"  BDCs with no dividend at all: {sum(not any(map(ok, d)) for d in D)}")
node = shutil.which("node")
src = (ROOT / "app/pages.js").read_text(encoding="utf-8").splitlines()
js = [s for s in src if s.startswith(("const quant", "const ols",
                                      "const mean", "const NN"))]
if node and len(js) == 4:
    v = [g[i] for i in range(1, len(g))]
    xs = [st.mean(G[u][q] for u in G if u != tk and ok(G[u][q]))
          for q in range(1, len(g))]
    code = "\n".join(js) + f"\nconst v={json.dumps(v)},x={json.dumps(xs)};" \
        "console.log(quant(v,.5), ols(x,v).r2)"
    out = subprocess.run([node, "-e", code], capture_output=True, text=True)
    a, b = map(float, out.stdout.split())
    print(f"node check: median diff {abs(a - quant(v, .5)):.1e},"
          f" R² diff {abs(b - ols(xs, v)[1]):.1e}")
