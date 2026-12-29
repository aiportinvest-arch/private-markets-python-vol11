"""Capítulo 21 (datos sintéticos): separa el resultado en wones de una
participación en dólares en resultado en dólares y parte cambiaria.
Tipos e importes inventados; no imita ningún método de cálculo fiscal."""


def split(usd0, fx0, usd1, fx1):
    """Compra usd0 al tipo fx0 y recibe usd1 al tipo fx1."""
    krw = usd1 * fx1 - usd0 * fx0
    usd_part = (usd1 - usd0) * fx0          # si el tipo no cambiara
    fx_part = usd1 * (fx1 - fx0)            # el resto es cambiario
    return krw, usd_part, fx_part


print("100 USD puestos a 1,300 wones por dólar (miles de wones, inventado)")
print(" USD vuelta  tipo salida | en wones = en dólares + cambiario")
for usd1 in (90, 100, 115):
    for fx1 in (1200, 1300, 1450):
        k, u, f = split(100, 1300, usd1, fx1)
        print(f"   {usd1:5}    {fx1:6,} | {k:+8,.0f} = {u:+8,.0f}"
              f" + {f:+8,.0f}")

print("\nPérdida en dólares con ganancia en wones, o al revés")
for usd1 in (90, 100, 115):
    for fx1 in (1200, 1300, 1450):
        k, u, f = split(100, 1300, usd1, fx1)
        if (u < 0 < k) or (k < 0 < u):
            print(f"  vuelven {usd1} USD, tipo {fx1:,}: dólares {u:+,.0f}"
                  f" / wones {k:+,.0f}")

# Varias distribuciones: cada una se fija en wones al tipo de ese día.
calls = [(-40, 1250), (-35, 1320), (-25, 1380)]           # llamadas (USD, tipo)
dists = [(30, 1290), (45, 1410), (50, 1350)]              # reparto (USD, tipo)
usd_net = sum(u for u, _ in calls + dists)
krw_net = sum(u * fx for u, fx in calls + dists)
avg_in = sum(u * fx for u, fx in calls) / sum(u for u, _ in calls)
print(f"\nVarias llamadas y repartos: neto en dólares {usd_net:+},\n  "
      f"neto en wones {krw_net:+,.0f} miles")
print(f"  Todo al tipo medio de las llamadas {avg_in:,.1f}: "
      f"{usd_net * avg_in:+,.0f} miles de wones")
print(f"  La diferencia {krw_net - usd_net * avg_in:+,.0f} sale de los tipos por fecha")
