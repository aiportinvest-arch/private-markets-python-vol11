"""Chapter 5: read PRESET and simOne from the site source, run them with node,
and match the J-curve low, recovery year and year-16 end with a Python port."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch05/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
lines = (ROOT / "app/pages.js").read_text(encoding="utf-8").splitlines()
pre_no = next(i for i, s in enumerate(lines) if s.startswith("const PRESET"))
sim_no = next(i for i, s in enumerate(lines)
              if s.startswith("function simOne"))
print("PRESET line", pre_no + 1, "/ simOne line", sim_no + 1)
PRESET = {k: {kk: float(vv) for kk, vv in
              re.findall(r"(\w+): ([\d.]+)", body)}
          for k, body in re.findall(r"(\w+): \{([^}]*)\}", lines[pre_no])}
RAMP = [1, 1.32, 2, 2, 2]


def sim_one(C, p, N):            # same as simOne in pages.js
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


def summary(s):                  # same definitions as min, by, end in lab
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
print("node result", "ok" if js_end else "none")

base = {"r": 0.25, "g": 0.10, "L": 10, "B": 2.5}   # simulator defaults
cases = [("commit 12 yr", base, 12)]
cases += [(k, PRESET[k], 16) for k in PRESET]
print("type           low  lowyr backyr   end(cum+v)   paid  js diff")
for name, p, n in cases:
    r = summary(sim_one(100, p, n))
    d = (f"{abs(js_end[name] - r['end']):.1e}" if name in js_end
         else "   -")
    print(f"{name:<14}{r['min']:6.1f} {r['miny']:5d} {r['by']:5d}"
          f"  {r['end']:10.1f}  {r['paid']:6.1f}  {d}")
