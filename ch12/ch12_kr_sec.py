"""12장: 국내 세컨더리 목적 벤처투자조합 집계(kr.json)를 다시 읽고,
화면 표의 '그해 등록 조합 중 비중'과 목적 구분 목록을 확인한다."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch12/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
KR = json.loads((ROOT / "data/kr.json").read_text(encoding="utf-8"))
V, F = KR["vt"], KR["fof"]

print("조합 자료 기준일", V["asof"], "/ 모태펀드 자료 기준일", F["asof"])
print("전체 조합", V["n"], "개, 세컨더리 목적", V["sec_total"], "개,",
      f"결성총액 {V['sec_amt_total']:.3f}조 원")
print("연도  전체  세컨더리  건수비중  금액비중")
for y, c, s, a, sa in zip(V["years"], V["count"], V["sec_count"],
                          V["amt"], V["sec_amt"]):
    if int(y) >= 2020:
        print(f"{y} {c:>5} {s:>8} {s / c * 100:8.1f}% {sa / a * 100:8.1f}%")

last = V["years"][-1]
print(f"{last}년은 {V['asof']} 까지만 들어 있는 부분 연도다")
# 15.0% 에서 전체 조합 수를 거꾸로 구하면
y = V["years"].index("2024")
print("2024년: 세컨더리", V["sec_count"][y], "÷ 0.150 =",
      round(V["sec_count"][y] / 0.150), "/ 실제 전체", V["count"][y])

print("목적 구분(상위 8개, 건수·결성총액 조 원):")
for name, n, amt in V["purpose"]:
    print(f"  {name:<10} {n:>5} {amt:7.3f}")
like = [p for p in V["purpose"] if p[0] in ("테일엔드", "LP지분유동화")]
print("세컨더리와 가까운데 따로 잡힌 목적:",
      ", ".join(f"{p[0]} {p[1]}개" for p in like),
      "→ 합치면", V["sec_total"] + sum(p[1] for p in like), "개")
print("세컨더리 조합 많은 운용사(상위 3):",
      ", ".join(f"{g} {k}" for g, k in V["sec_gp"][:3]))
g = sum(k for _, k in V["sec_gp"])
print(f"상위 10곳이 가진 조합 {g}개 = 전체 세컨더리의"
      f" {g / V['sec_total'] * 100:.1f}%")
