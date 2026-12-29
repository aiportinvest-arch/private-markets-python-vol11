"""Capítulo 18: datos sintéticos. Cuánto baja la correlación un valor
tasado suavizado, cuánto oscila por azar una correlación de 8 trimestres,
y cómo operan el mínimo de pares de corrf y el HHI. No son emisores."""
import numpy as np

rng = np.random.default_rng(18)


def corrf(a, b):                    # regla de pares de corrf en pages.js
    p = [(x, y) for x, y in zip(a, b)
         if x is not None and y is not None]
    if len(p) < min(8, max(5, int(len(a) * .7))):
        return None
    x, y = np.array(p).T
    return float(np.corrcoef(x, y)[0, 1])


def smooth_ret(r, a):               # valor tasado: recoge a del mercado
    v, s = 1.0, [1.0]
    m = np.cumprod(1 + r)
    for x in m:
        v = (1 - a) * v + a * x
        s.append(v)
    s = np.array(s)
    return s[1:] / s[:-1] - 1


NQ = 40
mkt = rng.normal(0.02, 0.08, NQ)
own = 0.9 * mkt + rng.normal(0.0, 0.05, NQ)     # activo ligado al mercado
print("1) Mismo activo: correlación con el mercado")
for a in (1.0, 0.5, 0.25):
    s = smooth_ret(own, a)
    c0 = corrf(list(mkt), list(s))
    c1 = corrf(list(mkt[:-1]), list(s[1:]))
    print(f"   traspaso {a:4.2f}: mismo trim. {c0:5.2f}, +1 {c1:5.2f}")

print("2) real 0.5: rango de correlaciones móviles de 8t (40t)")
z = rng.normal(size=(2, NQ))
x, y = z[0], 0.5 * z[0] + np.sqrt(0.75) * z[1]
roll = [corrf(list(x[i - 8:i]), list(y[i - 8:i])) for i in range(8, NQ + 1)]
print(f"   {len(roll)} ventanas: mín. {min(roll):.2f}, máx. {max(roll):.2f},"
      f" total {corrf(list(x), list(y)):.2f}")

print("3) pares mínimos: min(8, max(5, floor(ventana x 0.7)))")
for W, have in ((20, 6), (20, 8), (8, 5), (8, 4)):
    a = [None] * (W - have) + list(rng.normal(size=have))
    b = list(rng.normal(size=W))
    need = min(8, max(5, int(W * .7)))
    r = corrf(a, b)
    print(f"   ventana {W:2d}, {have} pares (mín. {need}): "
          f"{'vacía' if r is None else f'{r:.2f}'}")

w = np.array([40, 25, 15, 10, 10]) / 100
hhi = (w ** 2).sum()
print(f"4) pesos 40·25·15·10·10: HHI {hhi:.3f} ({hhi * 1e4:.0f} pts),"
      f"\n   número efectivo {1 / hhi:.1f}")
