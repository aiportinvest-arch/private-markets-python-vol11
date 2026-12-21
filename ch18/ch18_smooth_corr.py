"""18장: 합성 자료. 평가로 매끄러운 순자산이 상관을 얼마나 낮춰
보이는지, 8분기 창 상관이 우연만으로 얼마나 흔들리는지, corrf 의
최소 짝 규칙과 HHI 를 확인한다. 실제 종목 자료가 아니다."""
import numpy as np

rng = np.random.default_rng(18)


def corrf(a, b):                    # pages.js corrf 의 짝 수 규칙
    p = [(x, y) for x, y in zip(a, b)
         if x is not None and y is not None]
    if len(p) < min(8, max(5, int(len(a) * .7))):
        return None
    x, y = np.array(p).T
    return float(np.corrcoef(x, y)[0, 1])


def smooth_ret(r, a):               # 평가 가치: 시장 가치를 a 만큼 반영
    v, s = 1.0, [1.0]
    m = np.cumprod(1 + r)
    for x in m:
        v = (1 - a) * v + a * x
        s.append(v)
    s = np.array(s)
    return s[1:] / s[:-1] - 1


NQ = 40
mkt = rng.normal(0.02, 0.08, NQ)
own = 0.9 * mkt + rng.normal(0.0, 0.05, NQ)     # 시장과 함께 가는 자산
print("1) 같은 자산을 시장값과 평가값으로 볼 때 시장과의 상관")
for a in (1.0, 0.5, 0.25):
    s = smooth_ret(own, a)
    c0 = corrf(list(mkt), list(s))
    c1 = corrf(list(mkt[:-1]), list(s[1:]))
    print(f"   반영률 {a:4.2f}: 같은 분기 {c0:5.2f}, 한 분기 뒤 {c1:5.2f}")

print("2) 참 상관 0.5, 8분기 창을 굴린 상관의 범위(40분기)")
z = rng.normal(size=(2, NQ))
x, y = z[0], 0.5 * z[0] + np.sqrt(0.75) * z[1]
roll = [corrf(list(x[i - 8:i]), list(y[i - 8:i])) for i in range(8, NQ + 1)]
print(f"   창 {len(roll)}개: 최저 {min(roll):.2f}, 최고 {max(roll):.2f},"
      f" 전체 기간 {corrf(list(x), list(y)):.2f}")

print("3) 최소 짝 규칙: min(8, max(5, floor(창 x 0.7)))")
for W, have in ((20, 6), (20, 8), (8, 5), (8, 4)):
    a = [None] * (W - have) + list(rng.normal(size=have))
    b = list(rng.normal(size=W))
    need = min(8, max(5, int(W * .7)))
    r = corrf(a, b)
    print(f"   창 {W:2d}, 짝 {have}개 (필요 {need}): "
          f"{'빈칸' if r is None else f'{r:.2f}'}")

w = np.array([40, 25, 15, 10, 10]) / 100
hhi = (w ** 2).sum()
print(f"4) 비중 40·25·15·10·10: HHI {hhi:.3f} ({hhi * 1e4:.0f}점),"
      f" 실질 개수 {1 / hhi:.1f}")
