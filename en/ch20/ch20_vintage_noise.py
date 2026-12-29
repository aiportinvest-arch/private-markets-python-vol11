"""Chapter 20 (synthetic data): if growth differs by vintage, what does
splitting change? The screen model gives every vintage the same growth,
so end values match. Here noise (made up) is added to yearly growth.
Standard library and numpy only. No site source needed."""
import numpy as np

RAMP = [1, 1.32, 2, 2, 2]
PE = {"r": 0.25, "g": 0.12, "L": 10, "B": 2.5}   # screen's PE assumption


def sim_one(C, p, N, g_path):
    """Same as simOne, but growth changes each year: g_path[y]."""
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
    """Commit T over n years. market[t] is growth in calendar year t."""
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
    market = (PE["g"] + rng.normal(0, 0.15, 18)).tolist()  # made-up noise
    for n in res:
        res[n].append(program(n, market))

flat = program(3, np.full(18, PE["g"]))
print(f"No noise (screen model): end cum. {flat[0]:.1f}, peak {flat[1]:.1f}")
print(f"\n{TRIALS:,} synthetic scenarios, growth = 12% + normal noise (sd 15pp)")
print(" split| end cum.: 5%  med   95% width | peak out: med  95%")
for n, v in res.items():
    a = np.array(v)
    e5, e50, e95 = np.percentile(a[:, 0], [5, 50, 95])
    m50, m95 = np.percentile(a[:, 1], [50, 95])
    print(f"  {n}y | {e5:7.0f} {e50:5.0f} {e95:5.0f} {e95 - e5:5.0f} |"
          f" {m50:9.0f} {m95:5.0f}")
a1, a5 = np.array(res[1]), np.array(res[5])
worse = np.mean(a5[:, 0] < a1[:, 0])
print(f"\nScenarios where the 5-yr split ends below the 1-yr: {worse:.0%}")
