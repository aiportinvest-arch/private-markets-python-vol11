# ch08_try.py - Capítulo 8, pruébelo usted (datos sintéticos).
# (1) Compara media, mediana e intervalo 25-75% de una distribución con
#     cola a la derecha (tipo VC) y otra simétrica (tipo buyout).
# (2) Cuánto baja la media si los montos vacíos del Form D se llenan
#     con 0 (el `or 0.0` de build_data.py).
# (3) Con solo añadas jóvenes, la mediana de DPI queda en 0.
# Todo son datos sintéticos aleatorios, no cifras reales.
import numpy as np

rng = np.random.default_rng(8)
def q3(a):
    return np.percentile(a, [25, 50, 75])   # lineal, como pct del sitio

# (1) 54 valores cada una
vc = np.expm1(rng.normal(0.15, 0.6, 54)) * 35       # cola larga
bo = rng.normal(13.0, 7.0, 54)                          # simétrica
for name, a in (("tipo VC", vc), ("tipo buyout", bo)):
    p = q3(a)
    print(f"{name:11s} media {a.mean():6.1f}%  mediana {p[1]:6.1f}%  "
          f"rango {p[0]:6.1f}~{p[2]:6.1f}% (ancho {p[2] - p[0]:5.1f}pp)")
top5 = np.sort(vc)[-5:]
print(f"tipo VC: media 5 mayores {top5.mean():.1f}%, resto de 49 "
      f"{np.sort(vc)[:-5].mean():.1f}%")

# (2) 1,000 presentaciones; montos (millones USD) log-normales.
#     Se supone que el 30% de las casillas de monto están vacías.
sold = np.exp(rng.normal(1.0, 1.2, 1000))
blank = rng.random(1000) < 0.30
filled0 = np.where(blank, 0.0, sold)                    # como el sitio
print()
print(f"media real de todas          {sold.mean():.2f}M")
print(f"media con vacíos como cero   {filled0.mean():.2f}M "
      f"(divisor {len(filled0)})")
print(f"media sin las vacías         {sold[~blank].mean():.2f}M "
      f"(divisor {int((~blank).sum())})")

# (3) DPI: supuesto de cuándo empiezan las distribuciones, por edad
ages = np.concatenate([rng.integers(0, 4, 48), rng.integers(10, 18, 6)])
grown = np.clip(rng.normal(0.25 * ages - 1.5, 0.6), 0, None)
dpi = np.where(ages < 5, 0.0, grown)
dpi = np.where((ages >= 3) & (ages < 5), 0.01, dpi)
print()
print(f"{len(ages)} fondos, {int((ages <= 4).sum())} de 4 años o menos")
print("todos      cuartiles DPI [25, 50, 75]:", np.round(q3(dpi), 2))
print("10+ años   cuartiles DPI             :", np.round(q3(dpi[ages >= 10]), 2))
