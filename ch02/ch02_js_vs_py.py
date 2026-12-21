"""2장: pages.js 의 PRESET·simOne 두 줄을 그대로 node 로 돌리고,
같은 규칙을 파이썬으로 옮긴 값과 대조한다. 납입 규칙이 몇 곳에 적혀 있는지도 센다."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch02/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
lines = (ROOT / "app" / "pages.js").read_text(encoding="utf-8").splitlines()
preset_js = next(l for l in lines if l.startswith("const PRESET = "))
simone_js = next(l for l in lines if l.startswith("function simOne("))
PAT = (r"(\w+): \{ r: ([\d.]+), g: ([\d.]+), L: (\d+),"
       r" B: ([\d.]+) \}")
PRESET = {k: dict(r=float(r), g=float(g), L=int(L), B=float(B))
          for k, r, g, L, B in re.findall(PAT, preset_js)}


def sim_one(C, p, N):                     # simOne 의 파이썬 판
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
    print("node 가 없어 자바스크립트 대조는 건너뛴다")

print("유형     r     g    L    B  | 누적 바닥(연차)  흑자 전환  12년 누적  JS 대조")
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
          f" {lo:7.1f} ({y_lo:2d})  {y_pos!s:>6}년차  {cum[-1]:+8.1f}"
          f"  {diff}")

# 같은 납입 규칙(6년차까지만 납입)이 적힌 곳
src = "\n".join(lines)
for pat in (r"y <= 6 \?", r"y < 6 \?"):
    hits = [i + 1 for i, l in enumerate(lines) if re.search(pat, l)]
    print(f"'{pat.replace(chr(92), '')}' 이 있는 줄: {hits}")
print("ramp 배열 [1, 1.32, 2, 2, 2] 등장 횟수:",
      src.count("ramp = [1, 1.32, 2, 2, 2]"))
