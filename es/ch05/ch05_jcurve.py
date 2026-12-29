"""Capítulo 5: lee PRESET y simOne del código del sitio, los ejecuta con node
y compara el mínimo, la recuperación y el final al año 16 con Python."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch05/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
lines = (ROOT / "app/pages.js").read_text(encoding="utf-8").splitlines()
pre_no = next(i for i, s in enumerate(lines) if s.startswith("const PRESET"))
sim_no = next(i for i, s in enumerate(lines)
              if s.startswith("function simOne"))
print("PRESET línea", pre_no + 1, "/ simOne línea", sim_no + 1)
PRESET = {k: {kk: float(vv) for kk, vv in
              re.findall(r"(\w+): ([\d.]+)", body)}
          for k, body in re.findall(r"(\w+): \{([^}]*)\}", lines[pre_no])}
RAMP = [1, 1.32, 2, 2, 2]


def sim_one(C, p, N):            # igual que simOne de pages.js
    nav, unf, out = 0.0, C, []
    for y in range(1, N + 1):
        call = (min(1, p["r"] * (RAMP[y - 1] if y <= 5 else 2)) * unf
                if y <= 6 else 0)
        gr = nav * (1 + p["g"])
        rd = 1 if y >= p["L"] else (y / p["L"]) ** p["B"]
        dist = min(gr, rd * gr)
        nav = gr + call - dist
        unf -= call
        out.append({"net": dist - call, "nav": nav, "call": call})
    return out


def summary(s):                  # mismas definiciones que min, by, end de lab
    cum, c = [], 0.0
    for x in s:
        c += x["net"]
        cum.append(c)
    lo = min(cum)
    i_lo = cum.index(lo)
    by = next((i + 1 for i, v in enumerate(cum) if v >= 0 and i > i_lo), 0)
    paid = sum(x["call"] for x in s)
    return {"min": lo, "miny": i_lo + 1, "by": by,
            "end": cum[-1] + s[-1]["nav"], "paid": paid}


js = lines[pre_no] + "\n" + lines[sim_no] + """
const o = {};
for (const k of Object.keys(PRESET)) {
  const s = simOne(100, PRESET[k], 16); let c = 0;
  const cum = s.map(x => (c += x.net)); o[k] = cum.at(-1) + s.at(-1).nav;
}
console.log(JSON.stringify(o));"""
node = shutil.which("node")
js_end = {}
if node:
    p = subprocess.run([node, "-e", js], capture_output=True, text=True)
    js_end = json.loads(p.stdout) if p.returncode == 0 else {}
print("resultado node", "sí" if js_end else "no")

base = {"r": 0.25, "g": 0.10, "L": 10, "B": 2.5}   # valores iniciales
cases = [("commit 12 a.", base, 12)]
cases += [(k, PRESET[k], 16) for k in PRESET]
print("tipo           mín  añomín vuelve final(ac+v) aport. dif.js")
for name, p, n in cases:
    r = summary(sim_one(100, p, n))
    d = (f"{abs(js_end[name] - r['end']):.1e}" if name in js_end
         else "   -")
    print(f"{name:<14}{r['min']:6.1f} {r['miny']:5d} {r['by']:5d}"
          f"  {r['end']:10.1f}  {r['paid']:6.1f}  {d}")
