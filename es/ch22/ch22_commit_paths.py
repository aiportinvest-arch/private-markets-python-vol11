"""Capítulo 22: pasa a Python el simulador de compromisos y recalcula
las cifras de los perfiles A y C. Solo supuestos sintéticos y stdlib.
Origen: simulate() dentro de commit() en app/pages.js."""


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
print("1) Valores base (comp. 100, 12 años, 25% año 1, crec. 10%, vida 10, forma 2.5)")
print("   año  llam.  rep.     valor    acum. pendiente")
for r in rows:
    print(f"  {r['y']:>4} {r['call']:6.1f} {r['dist']:6.1f} {r['nav']:9.1f}"
          f" {r['cum']:7.1f} {r['unf']:5.1f}")
ly, lc, up, c10, unf = summary(rows)
print(f"  Fondo año {ly} {lc:.1f}, acum. positivo año {up}, año 10 {c10:.1f},"
      f" nunca pedido {unf:.1f}")

print("\n2) Perfil A: comp. 20 mill. wones (1 = 200 mil); en 10 mil wones")
CASES = [("base", {}), ("crec. 0%", {"G": 0}), ("crec. 5%", {"G": 5}),
         ("crec. 15%", {"G": 15}), ("forma 1", {"B": 1}), ("forma 4", {"B": 4})]
for name, kw in CASES:
    ly, lc, up, c10, _ = summary(simulate(**kw))
    upt = f"año {up}" if up else "nunca"
    end = round(c10 * 20)          # redondeo entero para no imprimir -0
    print(f"  {name:10s} fondo a{ly} {lc * 20:7,.0f}  positivo {upt:6s}"
          f"  año 10 {end:+7,d}")

print("\n3) Perfil C: comp. 50 mill. wones (1 = 500 mil), gastos 1,000 (10 mil)")
for r in rows[:10]:
    net = (r["dist"] - r["call"]) * 50
    ok = "sí" if net >= 1000 else ("en parte" if net > 0 else "no")
    print(f"  año {r['y']:>2} neto {net:+7,.0f}  acum. {r['cum'] * 50:+7,.0f}"
          f"  {ok}")
half = sum(r["dist"] for r in rows) / 2
acc, yh = 0.0, None
for r in rows:
    acc += r["dist"]
    if yh is None and acc >= half:
        yh = r["y"]
print(f"  Año en que llega la mitad de todas las distribuciones: {yh}")
r5 = rows[4]
print(f"  Valor del año 5: {r5['nav']:.1f} → {r5['nav'] * 50:,.0f},"
      f" con 10% menos {r5['nav'] * 45:,.0f}, con 20% {r5['nav'] * 40:,.0f}")

