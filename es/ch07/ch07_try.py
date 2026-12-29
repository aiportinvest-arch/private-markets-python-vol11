# ch07_try.py - Capítulo 7, pruébelo usted (datos sintéticos).
# Copia pct, q3 (None con menos de 5 datos) y los grupos de añada BUCK
# de build_data.py y separa los cuartiles de TIR de 60 fondos buyout
# inventados en 'todos' y 'maduros' (añada 2020 o anterior).
# Todas las cifras son datos sintéticos aleatorios, no fondos reales.
import random

MINN = 5
def pct(a, p):
    a = sorted(a); k = (len(a) - 1) * p; f = int(k); c = min(f + 1, len(a) - 1)
    return a[f] + (a[c] - a[f]) * (k - f)
def q3(a):
    if len(a) < MINN:
        return None
    return [round(pct(a, .25), 3), round(pct(a, .5), 3), round(pct(a, .75), 3)]
BUCK = [("≤2009", 0, 2009), ("2010–14", 2010, 2014), ("2015–18", 2015, 2018),
        ("2019–21", 2019, 2021), ("2022–24", 2022, 2024), ("2025+", 2025, 9999)]

rng = random.Random(7)
ASOF = 2026
funds = []
for i in range(60):
    v = 2006 + int(20 * rng.random() ** 0.6)   # más añadas recientes
    age = ASOF - v
    final = rng.gauss(13.0, 6.0)          # TIR ya madura (supuesto)
    # Supuesto de curva J: los fondos de menos de 4 años bajan
    j = -16.0 * max(0, 4 - age) / 4
    noise = rng.gauss(0, 3.0) * (1 + max(0, 6 - age) / 3)
    funds.append((v, round(final + j + noise, 1)))

all_irr = [x for _, x in funds]
mat_irr = [x for v, x in funds if v <= 2020]
print(f"{len(funds)} fondos ({len(mat_irr)} maduros, 2021 o después "
      f"{len(funds) - len(mat_irr)})")
print("todos   cuartiles TIR [25, 50, 75]:", q3(all_irr))
print("maduros cuartiles TIR [25, 50, 75]:", q3(mat_irr))
print()
print("añadas      n  mediana")
for b, lo, hi in BUCK:
    xs = [x for v, x in funds if lo <= v <= hi]
    q = q3(xs)
    med = f"{q[1]:6.1f}" if q else " vacío"
    print(f"{b:9s} {len(xs):4d}  {med}")
print()
# umbral de muestra: con cuatro datos sale None
print("q3 de un grupo de 4:", q3([10.0, 12.0, 14.0, 16.0]))
print("q3 de un grupo de 5:", q3([10.0, 12.0, 14.0, 16.0, 18.0]))
# cambiar el orden: ¿a qué tipo va un nombre 'Growth Credit'?
name = "Zeta Growth Credit Fund"
order_site = ["credit", "growth"]
order_alt = ["growth", "credit"]
hit = {"credit": "Credit" in name, "growth": "Growth" in name}
print("orden del sitio →", next(k for k in order_site if hit[k]),
      "/ orden invertido →", next(k for k in order_alt if hit[k]))
