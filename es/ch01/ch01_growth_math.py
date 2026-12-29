"""Capítulo 1: tres ilusiones al leer tasas de crecimiento, con datos sintéticos.
(1) El promedio de 3 años es una media geométrica, no aritmética.
(2) Un total declarado también crece cuando empiezan a declarar fondos nuevos.
(3) Saltos anuales parecen pausa y disparo si se comparan trimestre a trimestre.
Todos los números son sintéticos (no son datos de fondos). Solo biblioteca estándar."""
import random

# (1) tres variaciones anuales -> promedio de 3 años
r = [0.12, -0.03, 0.20]
prod = 1.0
for x in r:
    prod *= 1 + x
geo = prod ** (1 / 3) - 1
ari = sum(r) / len(r)
print("[1] tres variaciones anuales", [f"{x:+.0%}" for x in r])
print(f"    múltiplo acumulado {prod:.4f}")
print(f"    media geométrica (método de 3 años de la pantalla) {geo:.2%}")
print(f"    media aritmética {ari:.2%}  diferencia {ari - geo:.2%} pp")
# comparar con el valor de 12 trimestres atrás, como la pantalla, da lo mismo
nav0 = 100.0
nav12 = nav0 * prod
print(f"    (nav12 / nav0)^(1/3) - 1 = {(nav12 / nav0) ** (1 / 3) - 1:.2%}")

# (2) mismos fondos +5%: ¿cuánto crece el total al sumarse nuevos declarantes?
random.seed(7)
old = [random.uniform(0.5, 1.5) for _ in range(100)]     # fondos del año pasado
tot0 = sum(old)
grown = [v * 1.05 for v in old]                          # mismos fondos +5%
new = [random.uniform(0.5, 1.5) for _ in range(12)]      # primera declaración este año
tot1 = sum(grown) + sum(new)
print("\n[2] 100 fondos sintéticos + 12 que declaran por primera vez")
print(f"    total año anterior {tot0:.1f}, total este año {tot1:.1f}")
print(f"    cambio a 1 año del total declarado {tot1 / tot0 - 1:+.1%}")
print(f"    cambio a 1 año, solo los mismos fondos {sum(grown) / tot0 - 1:+.1%}")
print(f"    origen de la diferencia: nuevos {sum(new):.1f}"
      f" = {sum(new) / tot0:.1%} del total del año anterior")


# (3) escalones de +10% solo en el 4T: trimestre anterior vs cuatro atrás
nav = [100.0]
for i in range(1, 12):                            # 3 años = 12 trimestres
    nav.append(nav[-1] * (1.10 if i % 4 == 3 else 1.0))
qoq = [nav[i] / nav[i - 1] - 1 for i in range(1, 12)]
yoy = [nav[i] / nav[i - 4] - 1 for i in range(4, 12)]
print("\n[3] datos en escalón (+10% cada 4T)")
print("    vs trimestre anterior:", " ".join(f"{x:.0%}" for x in qoq))
print("    vs 4 trimestres atrás:", " ".join(f"{x:.0%}" for x in yoy))
