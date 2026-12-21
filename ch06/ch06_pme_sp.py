"""6장: 사이트의 S&P 500 환산지수(data/tools.json)로 계산기 예시의
KS-PME·Direct Alpha 를 다시 낸다. 보간 방식과 배당 가정도 바꿔 본다."""
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch06_pme_fixed import ROWS, YEAR_MS, ms, pme  # noqa: E402

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch06/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
SP = json.loads((ROOT / "data/tools.json").read_text("utf-8"))["sp500"]
T = [ms(d) for d in SP["dates"]]
I0 = SP["idx"]
print(f"지수 {len(T)}점  {SP['dates'][0]} ~ {SP['dates'][-1]}"
      f"  첫 값 {I0[0]}  끝 값 {I0[-1]}")
print('build.py 138줄의 조건 "sp500" in tl ->', "sp500" in SP,
      f"/ 최댓값 {max(I0)}")


def sp_index(log=True, div=0.0):   # pages.js idxAt (+ 선형 보간, 배당 가정)
    def idx(t):
        if t < T[0] or t > T[-1]:
            return None
        i = next(k for k, x in enumerate(T) if x >= t)
        if i <= 0:
            v = I0[0]
        else:
            f = (t - T[i - 1]) / (T[i] - T[i - 1])
            if log:
                v = math.exp(math.log(I0[i - 1])
                             + f * (math.log(I0[i]) - math.log(I0[i - 1])))
            else:
                v = I0[i - 1] + f * (I0[i] - I0[i - 1])
        return v * (1 + div) ** ((t - T[0]) / YEAR_MS)
    return idx


def show(name, rows, nav, idx):
    dates = [d for d, _ in rows] + ["2025-12-31"]
    if any(idx(ms(d)) is None for d in dates):      # 화면의 pme.err.range
        print(f"{name}: 지수 범위 밖 -> 계산하지 않음")
        return
    ks, da = pme(rows, nav, "2025-12-31", idx)
    print(f"KS-PME {ks:.4f}  Direct Alpha {da * 100:+.2f}%  {name}")


for nav in (600, 700, 800):
    show(f"평가 {nav}", ROWS, nav, sp_index())
show("선형 보간", ROWS, 700, sp_index(log=False))
show("배당 연 1.5% 가정", ROWS, 700, sp_index(div=0.015))
show("첫 납입 2016-06-30", [("2016-06-30", -250)] + ROWS[1:], 700,
     sp_index())

idx = sp_index()
a, b = idx(ms("2019-03-31")), idx(ms("2025-12-31"))
yrs = (ms("2025-12-31") - ms("2019-03-31")) / YEAR_MS
print(f"\n2019-03-31 지수 {a:.2f} -> 2025-12-31 지수 {b:.2f}"
      f"  연 {((b / a) ** (1 / yrs) - 1) * 100:.2f}% ({yrs:.2f}년)")
mid = (T[0] + T[1]) / 2
print(f"첫 두 분기 한가운데 날: 로그 {idx(mid):.3f}"
      f"  선형 {sp_index(log=False)(mid):.3f}")
