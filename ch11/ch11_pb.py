"""11장: 부동산·인프라 탭의 P/B 화면(trackingPB)을 사이트 자료로 다시 계산한다.
종목군(market.json)과 재무 비율(dart.json)을 잇고, 평균과 중앙값을 견준다."""
import json
import math
import os
import statistics as st
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
MK = json.loads((ROOT / "data/market.json").read_text(encoding="utf-8"))
DT = json.loads((ROOT / "data/dart.json").read_text(encoding="utf-8"))
U = MK["uni"]["real"]
KIND, Q = U["kind"], DT["quarters"]
print("종목군", len(U["tk"]), "곳:", dict(Counter(KIND.values())))
tks = [t for t in U["tk"] if t in DT["corps"]]
print("재무 비율이 있는 곳", len(tks), "통화",
      dict(Counter(MK["ccy"].get(t) for t in tks)))


def last(a):
    v = [x for x in a if x is not None]
    return v[-1] if v else None


lp = {t: last(DT["corps"][t]["pbr"]) for t in tks}
have = {t: v for t, v in lp.items() if v is not None}
print(f"최근 P/B 가 있는 곳 {len(have)}, 1배 미만"
      f" {sum(v < 1 for v in have.values())}")
by = {}
for t, v in have.items():
    by.setdefault(KIND[t], []).append(v)
for k, v in sorted(by.items()):
    print(f"  {k:<8} {len(v):>2}곳 중앙값 {st.median(v):5.2f}"
          f" 1배 미만 {sum(x < 1 for x in v)}")
print("  모기지:", ", ".join(f"{t} {lp[t]:.2f}"
                           for t in tks if KIND[t] == "mortgage"))

# 화면의 평균 P/B: 분기마다 값이 있는 종목이 절반 이상일 때만 평균
need = math.ceil(len(tks) / 2)
avg, med = [], []
for i in range(len(Q)):
    v = [DT["corps"][t]["pbr"][i] for t in tks
         if DT["corps"][t]["pbr"][i] is not None]
    avg.append(st.mean(v) if len(v) >= need else None)
    med.append(st.median(v) if len(v) >= need else None)
j = max((i for i in range(len(Q)) if avg[i]), key=lambda i: avg[i])
top = max(tks, key=lambda t: DT["corps"][t]["pbr"][j] or 0)
print(f"평균 P/B 최근 {last(avg):.2f}x, 중앙값 최근 {last(med):.2f}x")
print(f"평균 P/B 최고 {avg[j]:.2f}x ({Q[j]}), 그 분기 중앙값"
      f" {med[j]:.2f}x, 가장 큰 값 {top} {DT['corps'][top]['pbr'][j]:.1f}x")
kr = [t for t in tks if MK["ccy"].get(t) == "KRW"]
firsts = [next((i for i, v in enumerate(DT["corps"][t]["pbr"])
                if v is not None), None) for t in kr]
print("국내 종목 첫 P/B 분기", Q[min(i for i in firsts if i is not None)],
      "/ P/B 가 하나도 없는 국내 종목",
      [t for t, i in zip(kr, firsts) if i is None])
for name in ("pe", "vc", "hf", "sec", "credit"):
    n = sum(t in DT["corps"] for t in MK["uni"][name]["tk"])
    print(f"{name}: 종목군 {len(MK['uni'][name]['tk'])}곳 중 재무 비율 {n}곳")
