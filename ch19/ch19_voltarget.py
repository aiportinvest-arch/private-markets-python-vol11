"""19장: voltarget 의 날마다 비중 정하기를 파이썬으로 옮겨
market.json 의 바스켓에 돌리고, 목표·기간·비용을 바꿔 본다."""
import json
import math
import os
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch19/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
M = json.loads((ROOT / "data/market.json").read_text(encoding="utf-8"))


def stats(arr):                  # 연평균 수익, 연 변동성, 최대 낙폭
    rr = [arr[i] / arr[i - 1] - 1 for i in range(1, len(arr))]
    pk, mdd = -math.inf, 0.0
    for v in arr:
        pk = max(pk, v)
        mdd = min(mdd, v / pk - 1)
    cagr = (arr[-1] / arr[0]) ** (252 / (len(arr) - 1)) - 1
    return cagr, st.stdev(rr) * math.sqrt(252), mdd


def voltarget(k, T=0.12, Lb=40, cap=1.0, cost=0.0):
    a = M["idx"][k]
    r = [0.0] + [a[i] / a[i - 1] - 1 for i in range(1, len(a))]
    w = [0.0] * len(r)
    v1 = v2 = 100.0
    A, B = [v1], [v2]
    for i in range(1, len(r)):
        s = r[max(0, i - Lb):i]          # i 는 빠진다: 어제까지만
        vol = st.stdev(s) * math.sqrt(252) if len(s) >= 10 else None
        w[i] = min(cap, T / vol) if vol else 1.0
        turn = abs(w[i] - w[i - 1]) if i > 1 else 0.0
        v1 *= 1 + r[i] * w[i] - cost * turn
        v2 *= 1 + r[i]
        A.append(v1)
        B.append(v2)
    return stats(A), stats(B), st.mean(w[Lb:])


def show(label, res):
    (a1, a2, a3), (b1, b2, b3), w = res
    print(f"{label:11}{a1:+6.1%}{a2:6.1%}{a3:+7.1%} |{b1:+6.1%}"
          f"{b2:6.1%}{b3:+7.1%} |{w:5.0%}")


print("기준일", M["asof"], "· 일수", len(M["days"]))
print("열: 전략(수익 변동성 낙폭) | 그대로 보유(같은 셋) | 평균 비중")
for k in ("BDC", "BIZD", "MGR", "VC", "HF", "REAL", "SEC"):
    show(k, voltarget(k))
print("\nBDC 바스켓: T 목표, L 측정 일수, cost 회전당 비용")
for T, Lb in ((0.08, 40), (0.12, 20), (0.12, 120), (0.20, 40)):
    show(f"T{T:.0%} L{Lb}", voltarget("BDC", T, Lb))
for c in (0.001, 0.003):
    show(f"cost {c * 1e4:.0f}bp", voltarget("BDC", cost=c))
