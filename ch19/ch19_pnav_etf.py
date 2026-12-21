"""19장: market.json 으로 P/NAV 괴리 요약(tracking)과
ETF 추적오차(etftrack)를 다시 계산해 화면 문장과 맞춰 본다."""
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
print("기준일", M["asof"], "/ 분기", M["quarters"][0], "~", M["quarters"][-1])

# 1) tracking: 종목별 최근 값·z, 분기별 바스켓 평균(10곳 이상일 때)
rows = []
for tk in M["bdc"]:
    v = [x for x in M["pnav"][tk] if x is not None]
    z = (v[-1] - st.mean(v)) / st.stdev(v) if len(v) > 6 else None
    rows.append((tk, v[-1], st.mean(v), z))
avg = []
for i in range(len(M["quarters"])):
    v = [M["pnav"][tk][i] for tk in M["bdc"]
         if M["pnav"][tk][i] is not None]
    avg.append(st.mean(v) if len(v) >= 10 else None)
a_last = [x for x in avg if x is not None][-1]
lasts = sorted(r[1] - 1 for r in rows)
print(f"\n[P/NAV] 바스켓 최근 {a_last * 100 - 100:+.1f}% · 할인 "
      f"{sum(x < 0 for x in lasts)}/{len(rows)}곳\n  최근 값 중앙값 "
      f"{st.median(lasts) * 100:+.1f}% · 범위 {lasts[0] * 100:+.1f}%"
      f" ~ {lasts[-1] * 100:+.1f}%")
for tk, last, mean, z in sorted(rows, key=lambda r: r[3])[:3]:
    print(f"  z 하위 {tk:5} 최근 {(last - 1) * 100:+6.1f}%  평균 "
          f"{(mean - 1) * 100:+6.1f}%  z {z:+.1f}")
print(f"  z < -1 인 곳 {sum(r[3] < -1 for r in rows)}곳")


# 2) etftrack: 탭별 ETF 대 바스켓
def dret(k):
    a = M["idx"][k]
    return [0.0] + [a[i] / a[i - 1] - 1 for i in range(1, len(a))]


def corr(a, b):
    ma, mb = st.mean(a), st.mean(b)
    s = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return s / math.sqrt(sum((x - ma) ** 2 for x in a)
                         * sum((y - mb) ** 2 for y in b))


print(f"\n[ETF 추적] {len(M['days'])}일, 탭 ETF 바스켓 상관 추적오차 누적차이")
for tab, u in M["uni"].items():
    e, b = u["etf"], u["key"]
    ed, bd = dret(e), dret(b)
    te = st.stdev([x - y for x, y in zip(ed, bd)]) * math.sqrt(252)
    gap = M["idx"][e][-1] / M["idx"][b][-1] - 1
    print(f"  {tab:6} {e:5} {b:4} {corr(ed, bd):5.2f} {te * 100:6.1f}%"
          f" {gap * 100:+7.1f}%")

# 3) 일별 바스켓 지수가 움직이지 않은 날(수익률이 정확히 0)
flat = {k: sum(a[i] == a[i - 1] for i in range(1, len(a)))
        for k, a in M["idx"].items() if k in ("BDC", "MGR", "VC", "SEC")}
print("\n수익률 0 인 날:", flat)
