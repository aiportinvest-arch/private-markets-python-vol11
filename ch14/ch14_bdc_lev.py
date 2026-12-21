"""14장: 차입 화면 03번 패널의 '상장 BDC 부채비율(부채 ÷ 자산)'을
data/series.json 에서 다시 계산하고, 부채 ÷ 자본으로도 바꿔 본다."""
import json
import os
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch14/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
S = json.loads((ROOT / "data" / "series.json").read_text(encoding="utf-8"))
M = json.loads((ROOT / "data" / "mgr.json").read_text(encoding="utf-8"))
Q = S["quarters_fin"]
print(f"BDC {len(S['bdc'])}곳, 분기 {Q[0]}~{Q[-1]} ({len(Q)}개), "
      f"기준 {S['asof']}")


def last(a):
    return next((v for v in reversed(a) if v is not None), None)


rows, dropped = [], []
for tk, d in S["bdc"].items():
    navq = sum(v is not None for v in d["nav"])
    if navq < 8:                       # bdcStats 의 표본 조건
        dropped.append((tk, f"NAV 분기 {navq}개"))
        continue
    li, a = d["liab"][-1], d["assets"][-1]
    if not (li and a):                 # 화면 조건: 마지막 칸이 둘 다 있어야
        dropped.append((tk, "마지막 분기 부채·자산 없음"))
        continue
    da = last(d["liab"]) / last(d["assets"])
    eq = last(d["eq"])
    rows.append((tk, da, li / (a - li), eq))

rows.sort(key=lambda r: -r[1])
print()
print(" 종목   부채÷자산  부채÷(자산-부채)")
for tk, da, de, _ in rows:
    print(f" {tk:<5}  {da:8.1%}   {de:8.1%}")
das = [r[1] for r in rows]
des = [r[2] for r in rows]
print()
print(f"막대 수 {len(rows)}, 빠진 곳 {len(dropped)} {dropped}")
print(f"부채÷자산 중앙값 {st.median(das):.1%} "
      f"(최고 {max(das):.1%}, 최저 {min(das):.1%})")
print(f"같은 회사들의 부채÷자본 중앙값 {st.median(des):.1%}")
m = st.median(das)
print(f"중앙값 {m:.1%} 를 식으로 바꾸면 {m:.3f}/(1-{m:.3f}) = "
      f"{m / (1 - m):.1%}")

# 자본 항목(eq)과 자산-부채가 얼마나 맞는지 확인
gap = {tk: abs(eq - (S["bdc"][tk]["assets"][-1]
                     - S["bdc"][tk]["liab"][-1])) / eq
       for tk, _, _, eq in rows if eq}
big = max(gap, key=gap.get)
print(f"자본 공시값과 (자산-부채)의 차이: 중앙값 "
      f"{st.median(gap.values()):.2%}, 최대 {gap[big]:.2%} ({big})")

print()
print("사모주식 탭 03번: 상장 운용사 부채÷자산(같은 날짜일 때만 계산)")
for r in M["listed"]:
    v = "빈칸" if r["lev"] is None else f"{r['lev']:.1%}"
    print(f"  {r['t']:<5} {v}")
