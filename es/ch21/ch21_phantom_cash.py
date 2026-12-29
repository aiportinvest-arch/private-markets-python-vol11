"""Capítulo 21 (datos sintéticos): si hay renta gravable antes de terminar
las llamadas, ¿cuánto efectivo fiscal hace falta? Modelo de juguete.
Los flujos usan el supuesto PE de la pantalla (simOne); la renta gravable
se supone una parte fija de la ganancia de valor del año.
La tasa y la parte son inventadas; no son de ningún país."""

RAMP = [1, 1.32, 2, 2, 2]
PE = {"r": 0.25, "g": 0.12, "L": 10, "B": 2.5}


def flows(C, p, N):
    """Devuelve (llamada, reparto, ganancia de valor) de cada año."""
    nav, unf, out = 0.0, C, []
    for y in range(1, N + 1):
        rp = RAMP[y - 1] if y <= len(RAMP) else 2
        call = min(1, p["r"] * rp) * unf if y <= 6 else 0.0
        gain = nav * p["g"]
        gr = nav + gain
        rd = 1 if y >= p["L"] else (y / p["L"]) ** p["B"]
        dist = min(gr, rd * gr)
        nav = gr + call - dist
        unf -= call
        out.append((call, dist, gain))
    return out


def tax_cash(C=100.0, share=0.5, rate=0.25, N=14):
    """share: parte de la ganancia asignada como renta gravable (supuesta)
    rate: tasa inventada. extra: dinero traído de fuera para el impuesto."""
    rows, extra = [], 0.0
    for y, (call, dist, gain) in enumerate(flows(C, PE, N), 1):
        tax = gain * share * rate
        before = max(0.0, call - dist)          # efectivo sin impuesto
        after = max(0.0, call + tax - dist)     # efectivo con impuesto
        extra += after - before
        rows.append((y, call, dist, tax, after - before))
    return rows, extra


rows, extra = tax_cash()
print("Compromiso 100, supuesto PE, parte 50%, tasa inventada 25%")
print(" año  llam.  repar.  neto    imp.  efectivo extra por impuesto")
for y, call, dist, tax, ex in rows[:8]:
    print(f"  {y:2}  {call:5.1f}  {dist:5.1f}  {dist - call:+6.1f}"
          f"  {tax:5.2f}  {ex:8.2f}")
tot = sum(r[3] for r in rows)
print(f"\nImpuesto en 14 años {tot:.2f}; traído de fuera {extra:.2f} "
      f"({extra / tot:.0%})")
yrs = [r[0] for r in rows if r[4] > 1e-9]
print(f"Años con impuesto pagado desde fuera: {', '.join(map(str, yrs))}")

print("\nCambiando parte y tasa (efectivo extra, por compromiso 100)")
print(" parte\\tasa  15%    25%    35%")
for share in (0.3, 0.5, 0.8):
    cells = [tax_cash(share=share, rate=r)[1] for r in (0.15, 0.25, 0.35)]
    print(f"   {share:3.0%}   " + "  ".join(f"{c:5.2f}" for c in cells))
