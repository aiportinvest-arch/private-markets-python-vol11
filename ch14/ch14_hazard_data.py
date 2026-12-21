"""14장: 위험·유동성 묶음이 쓰는 Form PF 자료(data/pf.json)를 읽어
typeRisk(분기 변화 위험)와 총자산÷순자산·차입 비율을 다시 계산한다."""
import json
import os
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch14/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
pf = json.loads((ROOT / "data" / "pf.json").read_text(encoding="utf-8"))
PFK = ["pe", "vc", "hf", "re", "abs", "oth"]
NAME = {"pe": "사모주식", "vc": "벤처캐피탈", "hf": "헤지펀드",
        "re": "부동산", "abs": "증권화자산", "oth": "기타 사모"}


def qoq(a):
    return [None if i == 0 or a[i] is None or not a[i - 1]
            else a[i] / a[i - 1] - 1 for i in range(len(a))]


def type_risk(nav):
    g = [x for x in qoq(nav) if x is not None]
    pk, dd = float("-inf"), []
    for v in nav:
        if v is None:
            continue
        pk = max(pk, v)
        dd.append(v / pk - 1)
    return {"vol": st.stdev(g) * 2 if len(g) >= 8 else None,
            "worst": min(g), "dd": min(dd),
            "neg": sum(x < 0 for x in g) / len(g), "n": len(g)}


def last(a):
    return next((v for v in reversed(a) if v is not None), None)


Q = pf["quarters"]
print(f"Form PF {Q[0]}~{Q[-1]}, {len(Q)}개 분기 (기준 {pf['asof']})")
print()
print("유형        변동(연)  최악분기  최대낙폭  감소비중  표본")
for k in PFK:
    r = type_risk(pf["types"][k]["nav"])
    print(f"{NAME[k]:<8} {r['vol']:8.1%} {r['worst']:9.1%} "
          f"{r['dd']:9.1%} {r['neg']:8.0%} {r['n']:5d}")
print()
print("유형      변화0 분기  최고 분기        4분기 평균  1~3분기 평균")
for k in PFK:
    g = qoq(pf["types"][k]["nav"])
    idx = [i for i in range(1, len(Q)) if g[i] is not None]
    z = sum(g[i] == 0 for i in idx)
    b = max(idx, key=lambda i: g[i])
    q4 = [g[i] for i in idx if Q[i].endswith("Q4")]
    ot = [g[i] for i in idx if not Q[i].endswith("Q4")]
    print(f"{NAME[k]:<8} {z:6d}    {Q[b]} {g[b]:6.1%}   "
          f"{st.mean(q4):8.1%}   {st.mean(ot):8.1%}")
print()
print("유형       총자산  순자산  총÷순   차입비율  자산-10%면 순자산")
for k in PFK:
    t = pf["types"][k]
    g, n, b = last(t["gav"]), last(t["nav"]), last(t["borrow_pct"])
    lev = g / n
    print(f"{NAME[k]:<8} {g:7.0f} {n:7.0f} {lev:6.2f}x {b:8.1%}"
          f"   {-0.10 * lev:7.1%}")
print("(총자산·순자산은 Form PF 통계표 2.1·2.3 값 그대로)")
print()
# 차입 비율과 총÷순 사이의 관계: 차입÷총자산 = b 이면
# 총÷순 ≈ 1/(1-b) (차입 말고 다른 부채가 없을 때)
print("차입 비율로 거꾸로 짐작한 총÷순 = 1/(1-차입비율)")
for k in PFK:
    t = pf["types"][k]
    b = last(t["borrow_pct"])
    real = last(t["gav"]) / last(t["nav"])
    print(f"  {NAME[k]:<8} 짐작 {1 / (1 - b):5.2f}x  실제 {real:5.2f}x")
