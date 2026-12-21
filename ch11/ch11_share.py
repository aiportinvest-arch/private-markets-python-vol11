"""11장: 같은 '비중'의 두 분모(개관 화면 vs 사모 대 공모 화면)를
사이트 자료 kr.json 으로 다시 계산하고, Form PF 부동산 펀드 값을 읽는다."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
KR = json.loads((ROOT / "data/kr.json").read_text(encoding="utf-8"))
PF = json.loads((ROOT / "data/pf.json").read_text(encoding="utf-8"))
N = KR["nav"]
M, P, PUB = N["months"], N["private"], N["public_total"]
LINES = ["부동산", "특별자산"]

# pubpriView 와 같은 방식: 빈 값은 0 으로 더한다(|| 0)
priv = [sum((P[l][i] or 0) for l in LINES) for i in range(len(M))]
ov = [priv[i] / P["합계"][i] * 100 for i in range(len(M))]
pp = [priv[i] / (priv[i] + PUB[i]) * 100 for i in range(len(M))]
print("기준일", N["asof"], "월 수", len(M), M[0], "~", M[-1])
for i in (0, len(M) - 13, len(M) - 1):
    print(f"{M[i]} 부동산+특별 {priv[i]:5.1f}조 사모합계 {P['합계'][i]:5.1f}조"
          f" 공모합계 {PUB[i]:5.1f}조")
    print(f"        개관식 {ov[i]:5.2f}% | 사모대공모식 {pp[i]:5.2f}%")
k = max(range(len(M)), key=lambda i: pp[i])
print(f"사모대공모식 최고 {pp[k]:.2f}% ({M[k]})")
nulls = sum(P[l][i] is None for l in LINES for i in range(len(M)))
print("두 줄의 빈 달 수:", nulls)
for l in LINES:
    a = P[l]
    print(f"{l}: 최근 {a[-1]:.1f}조, 1년 전 {a[-13]:.1f}조,"
          f" 1년 변화 {(a[-1] / a[-13] - 1) * 100:+.1f}%")

# 한 줄이 빈 달이 생기면: 마지막 달 특별자산을 지워 본다(복사본)
sp = list(P["특별자산"])
sp[-1] = None
priv2 = P["부동산"][-1] + (sp[-1] or 0)
print(f"가정: 마지막 달 특별자산이 비면 사모대공모식"
      f" {priv2 / (priv2 + PUB[-1]) * 100:.2f}% (원래 {pp[-1]:.2f}%)")

# Form PF 부동산 펀드(미국)
T, Q = PF["types"]["re"], PF["quarters"]
for i in (-2, -1):
    print(f"Form PF {Q[i]}: 펀드 {T['n'][i]:,.0f}개, 순자산 {T['nav'][i]:,.0f}B,"
          f" 총자산 {T['gav'][i]:,.0f}B, 차입/총자산 {T['borrow_pct'][i]:.1%}")
g, n, b = T["gav"][-1], T["nav"][-1], T["borrow_pct"][-1]
print(f"총자산/순자산 {g / n:.3f}배, 차입만 있다고 볼 때 {1 / (1 - b):.3f}배,"
      f" 차입 외 부채 몫 {(g - n) / g - b:.1%}(총자산 대비)")
