"""Capítulo 16: datos sintéticos. Cuánto oscila la volatilidad medida
con 18 cambios trimestrales (desv. x 2) y cuánto la reduce un
patrimonio suavizado por tasación. No son emisores reales."""
import numpy as np

rng = np.random.default_rng(16)
DAYS_Q, NQ, SIG = 63, 19, 0.30          # 63 días por trimestre, 19 cierres
n_days = DAYS_Q * (NQ - 1)


def one_path():
    r = rng.normal(0.08 / 252, SIG / np.sqrt(252), n_days)
    px = 100 * np.exp(np.concatenate([[0.0], np.cumsum(r)]))
    return r, px[::DAYS_Q]               # rend. diarios, 19 precios de cierre


def qvol(q):                             # misma fórmula que bdcStats
    ch = q[1:] / q[:-1] - 1
    return ch.std(ddof=1) * 2


def smooth(q, a):                        # NAV tasado: recoge a del mercado
    s = [q[0]]
    for v in q[1:]:
        s.append((1 - a) * s[-1] + a * v)
    return np.array(s)


def maxdd(q):
    return (q / np.maximum.accumulate(q) - 1).min()


r, q = one_path()
print(f"volatilidad real {SIG:.0%}, una trayectoria")
print(f"  rend. diarios x sqrt(252): {r.std(ddof=1) * np.sqrt(252):.1%}")
print(f"  18 cambios trimestr. x 2 : {qvol(q):.1%}")
for a in (1.0, 0.5, 0.25):
    s = smooth(q, a)
    print(f"  traspaso {a:4.2f}: vol. {qvol(s):5.1%}, "
          f"caída máx. {maxdd(s):6.1%}")

est_d, est_q, est_s = [], [], []
for _ in range(2000):
    r, q = one_path()
    est_d.append(r.std(ddof=1) * np.sqrt(252))
    est_q.append(qvol(q))
    est_s.append(qvol(smooth(q, 0.25)))
pc = lambda a: np.percentile(a, [5, 50, 95]) * 100
print("\n2,000 trayectorias: percentiles 5, 50, 95 estimados")
for lab, a in (("diario x √252", est_d), ("trimestral x 2", est_q),
               ("tasación x 2", est_s)):
    p5, p50, p95 = pc(a)
    print(f"  {lab:<15} {p5:5.1f}% {p50:5.1f}% {p95:5.1f}%")
ratio = np.median(np.array(est_q) / np.array(est_s))
print(f"  volatilidad mercado / tasada (mediana): {ratio:.1f}x")

# cinco emisores con el mismo riesgo: el azar decide el ranking
first = np.zeros(5, int)
for _ in range(2000):
    v = [qvol(one_path()[1]) for _ in range(5)]
    first[int(np.argmin(v))] += 1
print("\n5 emisores, misma volatilidad real; veces como el\nde menor volatilidad:",
      first.tolist())
