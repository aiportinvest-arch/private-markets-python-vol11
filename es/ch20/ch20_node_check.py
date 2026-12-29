"""Capítulo 20: toma PRESET, simOne y las líneas de cálculo de portfolio y
rebalance de pages.js, las corre en node y las coteja con Python."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from ch20_portfolio import KS, load_preset, portfolio, rebalance

P = load_preset()                      # sin AIPORT_ROOT termina aquí
lines = (Path(os.environ["AIPORT_ROOT"]) / "app/pages.js").read_text(
    encoding="utf-8").splitlines()


def find(prefix, start=0):
    return next(i for i in range(start, len(lines))
                if lines[i].strip().startswith(prefix))


pre, sim = find("const PRESET"), find("function simOne")
pf = find("async function portfolio")
mk, ab = find("const mk = n =>", pf), find("const A = mk(1)", pf)
rb = find("async function rebalance")
r1, r3 = find("const p = PRESET[k]", rb), find("const steady", rb)
print(f"Líneas tomadas: {pre + 1}, {sim + 1}, {mk + 1}-{ab + 1}, {r1 + 1}-{r3 + 1}")
if not shutil.which("node"):
    print("falta node; se omite la comparación")
    sys.exit(0)

js = "\n".join([
    lines[pre], lines[sim],
    'const KS = ["pe", "vc", "credit", "real", "sec"], N = 18, T = 1000;',
    "const ws = [40, 10, 25, 15, 10], tw = 100; const out = {pf: {}, rb: {}};",
    lines[mk].strip(),
    "for (const sv of [1, 3, 5]) {", lines[ab].strip(),
    "out.pf[sv] = [-minC, minY, bk, Bm.cum.at(-1) + Bm.nav.at(-1)]; }",
    "const tg = 500, Y = 12, ov = 1;",
    "for (const k of KS) {", *[s.strip() for s in lines[r1:r3 + 1]],
    "out.rb[k] = [need, navPath[Y - 1], un[Y - 1]]; }",
    "console.log(JSON.stringify(out));"])
res = subprocess.run(["node", "-e", js], capture_output=True, text=True)
if res.returncode:
    print(res.stderr[-400:])
    sys.exit(1)
J = json.loads(res.stdout)

worst = 0.0
print("\nrepar.| node: máx. fondo recup. final | Python")
for n in (1, 3, 5):
    a, py = J["pf"][str(n)], portfolio(P, n)
    b = [py["min"], py["minY"], py["bk"], py["end"]]
    worst = max(worst, *(abs(x - y) for x, y in zip(a, b)))
    print(f" {n} a | {a[0]:7.2f} {a[1]:3} {a[2]:3} {a[3]:7.2f} |"
          f" {b[0]:7.2f} {b[1]:3} {b[2]:3} {b[3]:7.2f}")
print("\ntipo    | node: anual valor pendiente | Python")
for k in KS:
    a, py = J["rb"][k], rebalance(P, k)
    b = [py["an"], py["nav"], py["unf"]]
    worst = max(worst, *(abs(x - y) for x, y in zip(a, b)))
    print(f" {k:6} | {a[0]:7.2f} {a[1]:6.1f} {a[2]:6.1f} |"
          f" {b[0]:7.2f} {b[1]:6.1f} {b[2]:6.1f}")
print(f"\nMayor diferencia {worst:.2e}")
