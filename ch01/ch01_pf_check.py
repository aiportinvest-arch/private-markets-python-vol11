"""1장: pf.json·kr.json 으로 유형 개관·유형 비교 화면의 숫자를 다시 계산한다.
공개 자료(SEC Form PF 통계, 금융위 펀드 순자산)로 계산한 결과다."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch01/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
pf = json.loads((ROOT / "data" / "pf.json").read_text(encoding="utf-8"))
kr = json.loads((ROOT / "data" / "kr.json").read_text(encoding="utf-8"))
Q, T = pf["quarters"], pf["types"]
last = len(Q) - 1
PFK = ["pe", "vc", "hf", "re", "abs", "oth"]          # pages.js:428 과 같은 순서
NAME = {"pe": "사모주식", "vc": "벤처캐피탈", "hf": "헤지펀드",
        "re": "부동산", "abs": "증권화자산", "oth": "기타 사모"}


def yoy_at(a, i):                                     # pages.js:432
    if i >= 4 and a[i] is not None and a[i - 4]:
        return a[i] / a[i - 4] - 1
    return None


def c3_at(a, i):                                      # pages.js:485 의 c3
    return (a[i] / a[i - 12]) ** (1 / 3) - 1 if a[i] and a[i - 12] else None


# 1) 전체 규모: 첫 분기와 마지막 분기
tot = T["tot"]
years = last / 4
print(f"[1] 기간 {Q[0]} ~ {Q[last]} ({years}년)")
print(f"    순자산 {tot['nav'][0]:,.0f} -> {tot['nav'][last]:,.0f} (10억 달러)"
      f"  배수 {tot['nav'][last] / tot['nav'][0]:.2f}"
      f"  연평균 {(tot['nav'][last] / tot['nav'][0]) ** (1 / years) - 1:.1%}")
print(f"    펀드 수 {tot['n'][0]:,.0f} -> {tot['n'][last]:,.0f}"
      f"  배수 {tot['n'][last] / tot['n'][0]:.2f}")
for k, i in (("tot", 0), ("tot", last), ("pe", last)):
    avg = T[k]["nav"][i] * 10 / T[k]["n"][i]        # 10억 달러 -> 억 달러
    print(f"    펀드당 평균 순자산 {k:3s} {Q[i]}: {avg:.2f}억 달러")

# 2) 유형 비교표(화면 03 패널)와 같은 계산
rows = []
for k in PFK:
    a = T[k]["nav"]
    rows.append((k, T[k]["n"][last], a[last], yoy_at(a, last),
                 c3_at(a, last), T[k]["borrow_pct"][last],
                 a[last] - a[last - 4]))
six = sum(r[2] for r in rows)
print(f"\n[2] {Q[last]} 유형 비교 (비중 분모: 여섯 유형 합 {six:,.0f},"
      f" Form PF 합계 {tot['nav'][last]:,.0f})")
print("    유형        펀드수   순자산  비중6  비중합계  1년    3년   차입")
for k, n, nav, y, c3, b, _ in rows:
    print(f"    {NAME[k]:6s} {n:8,.0f} {nav:8,.0f} {nav / six:6.1%}"
          f" {nav / tot['nav'][last]:7.1%} {y:+6.1%} {c3:+6.1%} {b:5.1%}")
inc = {r[0]: r[6] for r in rows}
print(f"    1년 증가액: 사모주식 {inc['pe']:,.0f}, 벤처 {inc['vc']:,.0f}"
      f" -> {inc['pe'] / inc['vc']:.1f}배")

# 3) 사모주식 순자산의 분기별 변화: 4분기에 몰리는가
qoq = {1: [], 2: [], 3: [], 4: []}
for i in range(1, last + 1):
    a = T["pe"]["nav"]
    qoq[int(Q[i][-1])].append(a[i] / a[i - 1] - 1)
print("\n[3] 사모주식 순자산 직전 분기 대비 변화(평균)")
for qn, v in qoq.items():
    print(f"    Q{qn}: {sum(v) / len(v):+.2%} (관측 {len(v)}개)")

# 4) 국내 비중: PEF 한 줄 / 사모 합계
nav = kr["nav"]["private"]
pef, allp = nav["PEF"][-1], nav["합계"][-1]
print(f"\n[4] 국내 {kr['nav']['asof']}: PEF {pef:.2f}조원 / 사모 합계"
      f" {allp:.1f}조원 = {pef / allp:.2%}")
