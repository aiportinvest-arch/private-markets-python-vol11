"""Capítulo 14: convierte una misma senda de activos inventada en (1) un valor
suavizado por valoración y (2) uno con deuda, y compara typeRisk y la cola.
Todos los datos son sintéticos (semilla fija). Usa numpy."""
import numpy as np

rng = np.random.default_rng(14)
N = 52                                   # tantos trimestres como Form PF
r = rng.normal(0.02, 0.06, N - 1)        # rendimientos trimestrales ficticios
r[30:33] = [-0.12, -0.08, -0.05]         # se inserta una caída brusca


def path(rets, start=100.0):
    return start * np.concatenate([[1.0], np.cumprod(1 + rets)])


def smooth(rets, a=0.25):
    """La valoración se retrasa: actual = a*mercado + (1-a)*anterior."""
    out, prev = [], 0.0
    for x in rets:
        prev = a * x + (1 - a) * prev
        out.append(prev)
    return np.array(out)


def lever(rets, L, cost=0.01):
    """Repone bruto/neto = L cada trimestre (cost: interés trimestral)."""
    return L * rets - (L - 1) * cost


def quant(a, p):                          # fórmula de pages.js línea 621
    s = np.sort(a)
    k = (len(s) - 1) * p
    f = int(np.floor(k))
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def type_risk(nav):                       # medidas de pages.js línea 639
    g = nav[1:] / nav[:-1] - 1
    dd = nav / np.maximum.accumulate(nav) - 1
    return dict(vol=g.std(ddof=1) * 2, worst=g.min(), dd=dd.min(),
                neg=(g < 0).mean(), p5=quant(g, 0.05))


cases = {
    "Activos sin cambio": r,
    "Suavizado": smooth(r),
    "Deuda 1.10x": lever(r, 1.10),
    "Deuda 2.41x": lever(r, 2.41),
    "Deuda 2.78x": lever(r, 2.78),
}
print("senda                var.  peor tr.  caída bajas 5% inf")
for name, g in cases.items():
    k = type_risk(path(g))
    print(f"{name:<18} {k['vol']:6.1%} {k['worst']:7.1%} {k['dd']:7.1%}"
          f" {k['neg']:5.0%} {k['p5']:7.1%}")

g = smooth(r)
print()
print("quant igual a numpy.quantile(linear):",
      all(abs(quant(g, p) - np.quantile(g, p)) < 1e-12
          for p in (0.05, 0.25, 0.5, 0.75)))
print("Autocorrelación de orden 1  sin cambio "
      f"{np.corrcoef(r[1:], r[:-1])[0, 1]:+.2f}, suavizado "
      f"{np.corrcoef(g[1:], g[:-1])[0, 1]:+.2f}")
