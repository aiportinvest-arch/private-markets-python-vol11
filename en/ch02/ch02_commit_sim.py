"""Chapter 2: port of the commitment simulator (simulate, pages.js:386-394).
Slider defaults: commitment 100, 12 yr, call 25%, growth 10%, life 10, shape 2.5.
Hypothetical assumptions, not real fund data. Standard library only."""
from decimal import Decimal, ROUND_HALF_UP

RAMP = [1, 1.32, 2, 2, 2]


def simulate(C=100, N=12, r0=0.25, gr=0.10, L=10, B=2.5):
    nav, unf, cum, rows = 0.0, float(C), 0.0, []
    for y in range(1, N + 1):
        k = RAMP[y - 1] if y - 1 < len(RAMP) else 2          # ramp[y-1] ?? 2
        rc = min(1, r0 * k)
        call = rc * unf if y <= 6 else 0.0
        grown = nav * (1 + gr)
        rd = 1 if y >= L else (y / L) ** B
        dist = min(grown, rd * grown)
        nav = grown + call - dist
        unf -= call
        cum += dist - call
        rows.append(dict(y=y, call=call, dist=dist, nav=nav,
                         net=dist - call, cum=cum, unf=unf))
    return rows


def half_up(x, d=1):                     # same rounding as Intl.NumberFormat
    q = Decimal(1).scaleb(-d)
    return str(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))


rows = simulate()
print("year   call   dist     value     cum  unfund  exposure")
for r in rows:
    print(f"{r['y']:4d} {r['call']:6.1f} {r['dist']:6.1f} {r['nav']:8.1f}"
          f" {r['cum']:+7.1f} {half_up(r['unf']):>6s}"
          f" {r['nav'] + r['unf']:8.1f}")

paid = sum(r["call"] for r in rows)
low = min(rows, key=lambda r: r["cum"])
first_pos = next(r["y"] for r in rows if r["cum"] > 0)
peak = max(rows, key=lambda r: r["nav"] + r["unf"])
print(f"\ncalled total {paid:.1f}, distributed total {sum(r['dist'] for r in rows):.1f}")
print(f"cumulative low: year {low['y']} {low['cum']:.1f}; first positive: year {first_pos}")
print(f"peak exposure (value+unfunded): year {peak['y']}"
      f" {peak['nav'] + peak['unf']:.1f}")

for upto in (4, 12):                      # the per-year replay KPIs on screen
    u = rows[:upto]
    c = sum(r["call"] for r in u)
    d = sum(r["dist"] for r in u)
    print(f"through year {upto:2d}: called {c:.1f} distributed {d:.1f}"
          f" DPI {d / c:.2f}x TVPI {(d + u[-1]['nav']) / c:.2f}x")

u2 = rows[1]["unf"]
print(f"\nyear-2 unfunded, raw value {u2!r}")
print(f"  Python f'{{:.1f}}' -> {u2:.1f}  round half up -> {half_up(u2)}")

ten = rows[:10]                           # commitment KRW 100M = 100 units
avg_nav = sum(r["nav"] for r in ten) / 10 * 1e6
avg_unf = sum(r["unf"] for r in ten) / 10 * 1e6
print(f"KRW 100M commitment, 10-yr average value KRW {avg_nav:,.0f}"
      f"\naverage unfunded KRW {avg_unf:,.0f}")

for n in (8, 16):
    print(f"{n}-year horizon: final unfunded {simulate(N=n)[-1]['unf']:.2f}")
