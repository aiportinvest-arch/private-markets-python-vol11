"""Capítulo 20 (datos sintéticos): si cada añada crece distinto, ¿qué cambia
repartir? La pantalla da el mismo crecimiento a todas las añadas.
Aquí se suma ruido (inventado) al crecimiento de cada año.
Solo biblioteca estándar y numpy. No requiere el código del sitio."""
import numpy as np

RAMP = [1, 1.32, 2, 2, 2]
PE = {"r": 0.25, "g": 0.12, "L": 10, "B": 2.5}   # supuesto PE de pantalla


def sim_one(C, p, N, g_path):
    """Como simOne, pero el crecimiento cambia cada año: g_path[y]."""
    nav, unf, out = 0.0, C, []
    for y in range(1, N + 1):
        rp = RAMP[y - 1] if y <= len(RAMP) else 2
        call = min(1, p["r"] * rp) * unf if y <= 6 else 0.0
        gr = nav * (1 + g_path[y - 1])
        rd = 1 if y >= p["L"] else (y / p["L"]) ** p["B"]
        dist = min(gr, rd * gr)
        nav = gr + call - dist
        unf -= call
        out.append(dist - call)
    return out


def program(n, market, T=1000.0, N=18):
    """Reparte T en n años. market[t] es el crecimiento del año t."""
    net = np.zeros(N)
    for v in range(n):
        g = market[v:N]
        net[v:] += np.array(sim_one(T / n, PE, N - v, g))
    cum = np.cumsum(net)
    return cum[-1], -cum.min()


rng = np.random.default_rng(20)
TRIALS = 1000
res = {n: [] for n in (1, 3, 5)}
for _ in range(TRIALS):
    market = (PE["g"] + rng.normal(0, 0.15, 18)).tolist()  # ruido inventado
    for n in res:
        res[n].append(program(n, market))

flat = program(3, np.full(18, PE["g"]))
print(f"Sin ruido (modelo): acum. final {flat[0]:.1f}, máximo {flat[1]:.1f}")
print(f"\n{TRIALS:,} escenarios sintéticos, crec. = 12% + ruido normal (de 15 pp)")
print(" rep.| acum. final: 5% med. 95% rango | máx. inmov.: med.  95%")
for n, v in res.items():
    a = np.array(v)
    e5, e50, e95 = np.percentile(a[:, 0], [5, 50, 95])
    m50, m95 = np.percentile(a[:, 1], [50, 95])
    print(f"  {n} a | {e5:7.0f} {e50:5.0f} {e95:5.0f} {e95 - e5:5.0f} |"
          f" {m50:9.0f} {m95:5.0f}")
a1, a5 = np.array(res[1]), np.array(res[5])
worse = np.mean(a5[:, 0] < a1[:, 0])
print(f"\nEscenarios en que repartir en 5 años termina peor que en 1: {worse:.0%}")
