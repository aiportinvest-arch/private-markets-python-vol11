"""10장: 사이트 자료(market.json·series.json)로 P/NAV 요약과
NAV 지연 검증(navLagView)을 다시 계산해 화면 값과 맞춰 본다."""
import json
import math
import os
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch10/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
M = json.loads((ROOT / "data/market.json").read_text(encoding="utf-8"))
S = json.loads((ROOT / "data/series.json").read_text(encoding="utf-8"))
Q, B = M["quarters"], M["bdc"]

# 1) 분기별 P/NAV 중앙값·평균·할인 곳 수
print("분기    곳수 중앙값  평균  1미만")
for i, q in enumerate(Q):
    v = [M["pnav"][t][i] for t in B if M["pnav"][t][i]]
    if q in ("2022Q3", "2024Q2", "2025Q3", "2026Q3"):
        print(f"{q} {len(v):>4} {st.median(v):6.3f} {st.mean(v):5.3f}"
              f" {sum(x < 1 for x in v):>5}")
last = {t: [x for x in M["pnav"][t] if x][-1] for t in B}
avg = st.mean(last.values())
print(f"화면 결론: 평균 {avg * 100 - 100:+.1f}%,"
      f" {len(B)}곳 중 {sum(v < 1 for v in last.values())}곳 할인")
lo = sorted(last.items(), key=lambda x: x[1])
print("가장 낮은 셋:", ", ".join(f"{t} {v:.2f}" for t, v in lo[:3]))
print("가장 높은 셋:", ", ".join(f"{t} {v:.2f}" for t, v in lo[-3:]))
cur = {}
for t, d in S["bdc"].items():
    v = [x for x in d["nav"] if x is not None]
    cur[t] = v[-1] / max(v) - 1
near = sum(x > -0.10 for x in cur.values())
print(f"주당 NAV 가 고점의 10% 안쪽인 곳 {near}/{len(cur)},"
      f" 가장 깊은 곳 {min(cur, key=cur.get)} {min(cur.values()):.1%}")

# 2) navLagView 재구현: 주가 지수와 주당 NAV 지수
qi = {q: i for i, q in enumerate(Q)}
rows = []
for t, d in S["bdc"].items():
    px = [M["qidx"][t][qi[q]] if q in qi else None
          for q in S["quarters_fin"]]
    if px[0] is None or d["nav"][0] is None:
        print("첫 분기 값이 없어 빠진 종목:", t)
        continue
    rows.append((t, px, d["nav"]))


def base(a):
    return [v / a[0] * 100 if v is not None else None for v in a]


def dd(a):
    pk, out = -math.inf, []
    for v in a:
        if v is None:
            out.append(None)
            continue
        pk = max(pk, v)
        out.append(v / pk - 1)
    return out


def avg_at(series, i):
    v = [s[i] for s in series if s[i] is not None]
    return st.mean(v) if len(v) >= math.ceil(len(series) / 2) else None


n = len(S["quarters_fin"])
ap = [avg_at([base(r[1]) for r in rows], i) for i in range(n)]
an = [avg_at([base(r[2]) for r in rows], i) for i in range(n)]
print(f"종목 {len(rows)}곳, 낙폭: 주가 지수 {min(dd(ap)) * 100:.1f}%,"
      f" NAV 지수 {min(dd(an)) * 100:.1f}%")


def chg(a, i):
    if a[i] is None or a[i - 1] is None or not a[i - 1]:
        return None
    return a[i] / a[i - 1] - 1


for k in range(5):
    x, y = [], []
    for _, px, nav in rows:
        for i in range(1, n - k):
            dp, dn = chg(px, i), chg(nav, i + k)
            if dp is not None and dn is not None:
                x.append(dp)
                y.append(dn)
    print(f"{k}분기 뒤 상관 {st.correlation(x, y):.3f} (쌍 {len(x)})")
