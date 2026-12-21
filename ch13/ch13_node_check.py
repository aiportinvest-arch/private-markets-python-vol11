"""13장: 사이트의 fees 계산 세 줄을 pages.js 에서 그대로 떼어
node 로 돌리고, ch13_fees.py 의 파이썬 옮김과 값을 맞춰 본다."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from ch13_fees import fees

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch13/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "app" / "pages.js").read_text(encoding="utf-8")
lines = src.splitlines()

# fees 함수 안에서 계산 줄(const F = ... 부터 const net = ... 까지)
start = next(i for i, s in enumerate(lines)
             if s.startswith("async function fees("))
a = next(i for i in range(start, len(lines))
         if "const F = Math.min" in lines[i])
b = next(i for i in range(a, len(lines)) if "const net =" in lines[i])
body = "\n".join(s.strip() for s in lines[a:b + 1])
print(f"pages.js {a + 1}-{b + 1}줄을 떼어 냄 ({b - a + 1}줄)")
print("상수:", sorted(set(re.findall(r"\b0\.\d+\b", body))))

if not shutil.which("node"):
    print("node 가 없어 대조를 건너뛴다")
    sys.exit(0)

grid = [(m, hu, cu) for m in (1.5, 2.0, 2.7, 3.0, 3.5)
        for hu in (0.0, 0.08) for cu in (True, False)]
js = ("const g=%s; const out=[];\n"
      "for (const [m,hu,cu] of g) {\n"
      "const C=100,T=10,mf=0.02,ca=0.2;\n%s\n"
      "out.push([carry,nm,net]); }\n"
      "console.log(JSON.stringify(out));"
      % (json.dumps(grid), body))
res = subprocess.run(["node", "-e", js], capture_output=True,
                     text=True, check=True)
jsv = json.loads(res.stdout)

worst = 0.0
print()
print(" 총배수 허들 캐치업 | node 순배수 | 파이썬 순배수")
for (m, hu, cu), (carry, nm, net) in zip(grid, jsv):
    py = fees(m=m, hu=hu, cu=cu)
    worst = max(worst, abs(py["nm"] - nm), abs(py["carry"] - carry))
    print(f" {m:4.1f}x {hu:4.0%} {'켬' if cu else '끔':>3}  |"
          f"   {nm:7.4f}x  |   {py['nm']:7.4f}x")
print()
print(f"조합 {len(grid)}개, 가장 큰 차이 {worst:.2e}")

# 화면에서 읽은 값(그림 13-1, 13-3, 13-4)과 맞추기
screen = {(2.0, 0.08, True): 1.60, (3.0, 0.08, True): 2.16,
          (3.0, 0.08, False): 2.35}
for (m, hu, cu), shown in screen.items():
    v = fees(m=m, hu=hu, cu=cu)["nm"]
    ok = "맞음" if round(v, 2) == shown else "다름"
    print(f"화면 {shown:.2f}x  계산 {v:.4f}x  -> {ok}")
