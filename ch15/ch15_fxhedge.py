"""15장: 환헤지 비용 화면(pages.js fxhedge)을 data/extra.json 의 금리차로
다시 계산하고, 슬라이더 기본값의 반올림이 결과를 얼마나 바꾸는지 본다."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch15/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
E = json.loads((ROOT / "data" / "extra.json").read_text(encoding="utf-8"))
R = E["rates"]
Q, cost = R["quarters"], R["hedge_cost"]
print(f"금리 분기 {Q[0]}~{Q[-1]} ({len(Q)}개)")

# hedge_cost = 미국 3개월 - 국내 CD 91일 (build_extra.py 32줄)
bad = [q for q, c, u, k in zip(Q, cost, R["us3m"], R["kr_cd91"])
       if abs(c - (u - k)) > 0.0015]
print(f"금리차 = 미국3개월 - CD91일 이 맞지 않는 분기: {bad or '없음'}")
print()
print("최근 6개 분기  미국3개월  CD91일  금리차")
for q, u, k, c in list(zip(Q, R["us3m"], R["kr_cd91"], cost))[-6:]:
    print(f"  {q}     {u:6.3f}   {k:6.3f}  {c:+6.3f}")
neg = [q for q, c in zip(Q, cost) if c < 0]
print(f"금리차가 음수(헤지가 오히려 이익)인 분기 {len(neg)}개: "
      f"{neg[0] if neg else '-'} ~ {neg[-1] if neg else '-'}")
print(f"가장 높은 분기 {Q[cost.index(max(cost))]} {max(cost):.3f}%p")
us = R["us10y"][-1] - R["us2y"][-1]
kr = R["kr10y"][-1] - R["kr3y"][-1]
print(f"같은 분기 곡선 기울기: 미국 10년-2년 {us:+.2f}%p, "
      f"국내 10년-3년 {kr:+.2f}%p")
print()

cur = next(c for c in reversed(cost) if c is not None)
slider = round(cur * 10) / 10          # Math.round(cur * 10) / 10
print(f"최신 금리차 {cur:.3f}%p -> 슬라이더 기본값 {slider:.1f}%p")


def hedge(A=1000, H=0.80, Y=3, S=0.009):
    yr = A * H * S
    return yr, yr * Y, H * S


for lab, s in [("슬라이더 값", slider), ("자료 값", cur)]:
    yr, tot, drag = hedge(S=s / 100)
    print(f"  {lab:<6} {s:5.3f}%p: 연 {yr:5.2f}, 3년 {tot:5.2f}, "
          f"수익률 깎임 {drag:.3%}")
print()
print("헤지 비율별 연 비용(자산 1,000, 금리차 = 슬라이더 값)")
for H in [0.0, 0.5, 0.8, 1.0]:
    print(f"  {H:4.0%}: {hedge(H=H, S=slider / 100)[0]:5.1f}")
print()
# 화면 코드에 있으나 어디에도 표시되지 않는 계산(g = 0.09)
A, Y, g = 1000, 3, 0.09
gross = A * ((1 + g) ** Y - 1)
yr, tot, _ = hedge(S=slider / 100)
print(f"쓰이지 않는 계산: 9%로 3년 불린 이익 {gross:.1f}, "
      f"헤지 비용 뺀 값 {gross - tot:.1f} ({tot / gross:.1%} 깎임)")
