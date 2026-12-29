"""Chapter 22: port the commitment simulator to Python and recompute the
numbers of profiles A and C. Synthetic assumptions only; stdlib only.
Ported from simulate() inside commit() in app/pages.js."""


def simulate(C=100, N=12, R=25, G=10.0, L=10, B=2.5):
    r0, gr, ramp = R / 100, G / 100, [1, 1.32, 2, 2, 2]
    nav, unf, cum, rows = 0.0, float(C), 0.0, []
    for y in range(1, N + 1):
        rc = min(1, r0 * (ramp[y - 1] if y - 1 < len(ramp) else 2))
        call = rc * unf if y <= 6 else 0.0
        grown = nav * (1 + gr)
        rd = 1 if y >= L else (y / L) ** B
        dist = min(grown, rd * grown)
        nav = grown + call - dist
        unf -= call
        cum += dist - call
        rows.append(dict(y=y, call=call, dist=dist, nav=nav, cum=cum, unf=unf))
    return rows


def summary(rows):
    low = min(rows, key=lambda r: r["cum"])
    up = next((r["y"] for r in rows if r["cum"] > 1e-9), None)
    return low["y"], low["cum"], up, rows[9]["cum"], rows[-1]["unf"]


rows = simulate()
print("1) Defaults (commit 100, 12 yr, 25% yr 1, growth 10%, life 10, shape 2.5)")
print("  year   call   dist     value    cum.  unfunded")
for r in rows:
    print(f"  {r['y']:>4} {r['call']:6.1f} {r['dist']:6.1f} {r['nav']:9.1f}"
          f" {r['cum']:7.1f} {r['unf']:5.1f}")
ly, lc, up, c10, unf = summary(rows)
print(f"  Trough year {ly} {lc:.1f}, cum. positive year {up}, year 10 {c10:.1f},"
      f" never-called {unf:.1f}")

print("\n2) Profile A: commit 20m won (1 = 200k won); amounts in 10k won")
CASES = [("default", {}), ("growth 0%", {"G": 0}), ("growth 5%", {"G": 5}),
         ("growth 15%", {"G": 15}), ("shape 1", {"B": 1}), ("shape 4", {"B": 4})]
for name, kw in CASES:
    ly, lc, up, c10, _ = summary(simulate(**kw))
    upt = f"year {up}" if up else "never"
    end = round(c10 * 20)          # round to an integer so -0 does not print
    print(f"  {name:10s} trough y{ly} {lc * 20:7,.0f}  positive {upt:6s}"
          f"  year 10 {end:+7,d}")

print("\n3) Profile C: commit 50m won (1 = 500k won), living costs 1,000 (10k won)")
for r in rows[:10]:
    net = (r["dist"] - r["call"]) * 50
    ok = "yes" if net >= 1000 else ("partly" if net > 0 else "no")
    print(f"  year {r['y']:>2} net {net:+7,.0f}  cum. {r['cum'] * 50:+7,.0f}"
          f"  {ok}")
half = sum(r["dist"] for r in rows) / 2
acc, yh = 0.0, None
for r in rows:
    acc += r["dist"]
    if yh is None and acc >= half:
        yh = r["y"]
print(f"  Year by which half of all distributions arrive: {yh}")
r5 = rows[4]
print(f"  Year-5 value {r5['nav']:.1f} → {r5['nav'] * 50:,.0f},"
      f" at 10% off {r5['nav'] * 45:,.0f}, at 20% off {r5['nav'] * 40:,.0f}")

