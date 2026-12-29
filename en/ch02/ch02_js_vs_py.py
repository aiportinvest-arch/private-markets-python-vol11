"""Chapter 2: run the PRESET and simOne lines of pages.js as they are with node,
compare with a Python port, and count where the call rule is written."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch02/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
lines = (ROOT / "app" / "pages.js").read_text(encoding="utf-8").splitlines()
preset_js = next(l for l in lines if l.startswith("const PRESET = "))
simone_js = next(l for l in lines if l.startswith("function simOne("))
PAT = (r"(\w+): \{ r: ([\d.]+), g: ([\d.]+), L: (\d+),"
       r" B: ([\d.]+) \}")
PRESET = {k: dict(r=float(r), g=float(g), L=int(L), B=float(B))
          for k, r, g, L, B in re.findall(PAT, preset_js)}


def sim_one(C, p, N):                     # Python version of simOne
    nav, unf, out = 0.0, float(C), []
    ramp = [1, 1.32, 2, 2, 2]
    for y in range(1, N + 1):
        k = ramp[y - 1] if y <= len(ramp) else 2
        call = min(1, p["r"] * k) * unf if y <= 6 else 0.0
        gr = nav * (1 + p["g"])
        rd = 1 if y >= p["L"] else (y / p["L"]) ** p["B"]
        dist = min(gr, rd * gr)
        nav = gr + call - dist
        unf -= call
        out.append({"net": dist - call, "nav": nav})
    return out


node = shutil.which("node")
js_out = None
if node:
    harness = (preset_js + "\n" + simone_js + "\nconsole.log(JSON.stringify("
               "Object.fromEntries(Object.entries(PRESET).map(([k, p]) =>"
               " [k, simOne(100, p, 12)]))));\n")
    res = subprocess.run([node, "-"], input=harness, capture_output=True,
                         text=True, encoding="utf-8", timeout=30)
    js_out = json.loads(res.stdout)
else:
    print("node not found: the JavaScript comparison is skipped")

print("type     r    g    L    B  | low (year)     positive  12y cum  vs JS")
for k, p in PRESET.items():
    py = sim_one(100, p, 12)
    cum, c = [], 0.0
    for r in py:
        c += r["net"]
        cum.append(c)
    lo = min(cum)
    y_lo = cum.index(lo) + 1
    y_pos = next((i + 1 for i, v in enumerate(cum) if v > 0), None)
    diff = "-"
    if js_out:
        diff = max(abs(a["net"] - b["net"]) + abs(a["nav"] - b["nav"])
                   for a, b in zip(py, js_out[k]))
        diff = f"{diff:.1e}"
    print(f"{k:6s} {p['r']:.2f} {p['g']:.2f} {p['L']:3d} {p['B']:4.1f} |"
          f" {lo:7.1f} ({y_lo:2d})  yr {y_pos!s:>5}  {cum[-1]:+8.1f}"
          f"  {diff}")

# where the same call rule (calls only through year 6) is written
src = "\n".join(lines)
for pat in (r"y <= 6 \?", r"y < 6 \?"):
    hits = [i + 1 for i, l in enumerate(lines) if re.search(pat, l)]
    print(f"'{pat.replace(chr(92), '')}' found at lines: {hits}")
print("times the ramp array [1, 1.32, 2, 2, 2] appears:",
      src.count("ramp = [1, 1.32, 2, 2, 2]"))
