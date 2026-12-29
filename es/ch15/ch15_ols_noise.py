"""Capítulo 15: ajusta ols (pages.js línea 638) a datos sintéticos con
pendiente real -2.4 y mira cómo cambian pendiente y R² con más ruido."""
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


TRUE_B, N = -2.4, 51                       # 51 puntos, como en pantalla
rng = random.Random(15)
# cambios trimestrales de tasa: casi 0, a veces grandes (sintéticos)
dx = [rng.choice([0.0, 0.0, 0.0, 0.25, -0.25, 0.5, 0.75, -1.0])
      + rng.gauss(0, 0.05) for _ in range(N)]

print("ruido | una muestra: pend. R²  | 200: signo contrario   pend. 5~95%")
for noise in [0.5, 2.0, 4.0, 7.4]:          # ruido: desv. estándar (pp)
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
print(f"Desv. estándar de cambios de tasa {st.stdev(dx):.2f} pp, "
      f"puntos con |x|<0.1: {sum(abs(x) < 0.1 for x in dx)} de {N}")

# cuánto mueve un punto la pendiente: se quita el mayor cambio de tasa
noise = 4.0
ys = [3.0 + TRUE_B * x + rng.gauss(0, noise) for x in dx]
b_all = ols(dx, ys)[0]
j = max(range(N), key=lambda i: abs(dx[i]))
b_drop = ols(dx[:j] + dx[j + 1:], ys[:j] + ys[j + 1:])[0]
print(f"Ruido 4.0: pendiente {b_all:+.2f}; sin el mayor cambio de tasa "
      f"({dx[j]:+.2f} pp): {b_drop:+.2f}")
