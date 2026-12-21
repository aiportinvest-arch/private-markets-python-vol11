"""15장: 진짜 기울기 -2.4 를 심은 합성 자료에 ols(pages.js 638줄)를
맞춰, 잡음이 커질 때 기울기와 R²가 어떻게 흔들리는지 본다. 자료는 합성이다."""
import random
import statistics as st


def ols(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    b = sxy / sxx if sxx else 0
    return b, sxy * sxy / (sxx * syy) if sxx and syy else 0


TRUE_B, N = -2.4, 51                       # 화면과 같은 51개 점
rng = random.Random(15)
# 금리 분기 변화: 대부분 0 근처, 가끔 크게 움직인다(합성)
dx = [rng.choice([0.0, 0.0, 0.0, 0.25, -0.25, 0.5, 0.75, -1.0])
      + rng.gauss(0, 0.05) for _ in range(N)]

print("잡음 | 한 번 뽑은 기울기  R²  | 200번 중 부호 반대  기울기 5~95%")
for noise in [0.5, 2.0, 4.0, 7.4]:          # 잡음: 표준편차(%p)
    ys = [3.0 + TRUE_B * x + rng.gauss(0, noise) for x in dx]
    b, r2 = ols(dx, ys)
    bs = []
    for _ in range(200):
        y2 = [3.0 + TRUE_B * x + rng.gauss(0, noise) for x in dx]
        bs.append(ols(dx, y2)[0])
    bs.sort()
    flip = sum(v > 0 for v in bs) / len(bs)
    print(f" {noise:4.1f} |  {b:+7.2f}        {r2:5.2f} |"
          f"   {flip:6.1%}       {bs[10]:+6.2f} ~ {bs[189]:+6.2f}")

print()
print(f"금리 변화 표준편차 {st.stdev(dx):.2f}%p, "
      f"0 근처(|x|<0.1) 점 {sum(abs(x) < 0.1 for x in dx)}개 / {N}개")

# 점 하나가 기울기를 얼마나 움직이나: 가장 큰 금리 변화 점을 뺀다
noise = 4.0
ys = [3.0 + TRUE_B * x + rng.gauss(0, noise) for x in dx]
b_all = ols(dx, ys)[0]
j = max(range(N), key=lambda i: abs(dx[i]))
b_drop = ols(dx[:j] + dx[j + 1:], ys[:j] + ys[j + 1:])[0]
print(f"잡음 4.0 에서 기울기 {b_all:+.2f}, 금리 변화가 가장 큰 점"
      f"({dx[j]:+.2f}%p) 하나를 빼면 {b_drop:+.2f}")
