"""17장: 합성 자료. 타임머신 경로의 빈 분기·빈 배당, 고유 위험의
'자기 자신 빼기', 바스켓 평균 방식의 차이를 작은 숫자로 확인한다."""
import numpy as np


def path(nav, div):                 # pages.js timemachine 의 path(시작 0)
    v, out = 100.0, [100.0]
    for i in range(1, len(nav)):
        n0, n1 = nav[i - 1], nav[i]
        if n0 is None or n1 is None or not n0:
            out.append(None)
            continue
        v *= 1 + (n1 - n0 + (div[i] or 0)) / n0
        out.append(round(v, 2))
    return out


nav = [10.0, 10.2, None, 10.6, 10.8]
div = [None] * 5
print("1) 빈 분기:", path(nav, div))
print("   실제 NAV 변화 10.0 → 10.8 = +8.0%, 경로 끝",
      f"{path(nav, div)[-1] - 100:+.1f}%")

flat = [10.0] * 9
full = [None] + [0.25] * 8
half = [None] + [0.25, None] * 4
print("2) NAV 10 그대로, 분기 배당 0.25:",
      f"모두 있음 {path(flat, full)[-1] - 100:+.1f}%,",
      f"절반 빈 칸 {path(flat, half)[-1] - 100:+.1f}%")

rng = np.random.default_rng(17)
NQ, K = 18, 6
mkt = rng.normal(0.02, 0.06, NQ)
G = np.array([mkt * b + rng.normal(0, 0.06, NQ)
              for b in (0.6, 0.8, 1.0, 1.0, 1.2, 1.4)])


def r2(x, y):
    return np.corrcoef(x, y)[0, 1] ** 2


print("3) 6종목, 다른 종목 평균 대 자기 포함 평균의 R²")
for i in range(K):
    oth = np.delete(G, i, axis=0).mean(axis=0)
    print(f"   종목 {i + 1}: 자기 제외 {r2(oth, G[i]):.2f}"
          f"  자기 포함 {r2(G.mean(axis=0), G[i]):.2f}")

R = np.array([[0.30, -0.20, 0.10, 0.05],
              [-0.10, 0.05, 0.02, 0.03]])          # 두 종목 분기 수익률
paths = np.cumprod(1 + R, axis=1) * 100
hold = paths[:, -1].mean()
reb = np.prod(1 + R.mean(axis=0)) * 100
print(f"4) 바스켓: 경로 평균(처음 같은 비중 뒤 방치) {hold - 100:+.2f}%")
print(f"   매 분기 같은 비중으로 재조정          {reb - 100:+.2f}%")
