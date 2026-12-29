# ch09_try.py - Capítulo 9, pruébelo usted (datos sintéticos).
# (1) Cuanto mayor bruto ÷ neto (L), más pega una caída en el patrimonio.
#     Cálculo simple: sin otros pasivos, comisiones ni derivados.
# (2) El mismo 'patrimonio x2.29' puede salir de distintas mezclas de
#     rendimiento y entradas; se muestra con trayectorias sintéticas.
# (3) Con un límite trimestral de reembolso, cuántos trimestres tarda.
# Todas las cifras son supuestos, no fondos reales.

# (1) cambio del neto = L x cambio del activo (deuda fija)
print("L (bruto÷neto)   activo -5% -10%  -20%")
for name, L in (("VC 1.04", 1.04), ("PE 1.10", 1.10),
                ("Cobert. 2.41", 2.41), ("Titul. 2.78", 2.78)):
    row = [L * x for x in (-5, -10, -20)]
    print(f"{name:14s}" + "".join(f"{v:7.1f}%" for v in row))
print("Si L supera 1/0.2 = 5, una caída de 20% agota el patrimonio:",
      round(1 / 0.20, 1))

# (2) Trayectorias que multiplican por 2.29 en 51 trimestres
Q = 51
target = 2.29
def path(r_q):
    """Dado el rendimiento r_q, el resto lo pone una tasa de entradas f."""
    f = target ** (1 / Q) / (1 + r_q) - 1
    nav, ret_only = 100.0, 100.0
    for _ in range(Q):
        nav *= (1 + r_q) * (1 + f)
        ret_only *= 1 + r_q
    return f, nav, ret_only
for r in (0.005, 0.015, 0.025):
    f, nav, ro = path(r)
    print(f"rend. {r*100:.1f}%/trim., entradas {f*100:+.2f}% → neto "
          f"x{nav/100:.2f} (solo rend. x{ro/100:.2f})")

# (3) Límite 10% del neto por trimestre; piden reembolsar el 30% de golpe
nav, queue, gate = 100.0, 30.0, 0.10
q = 0
while queue > 1e-9:
    q += 1
    cap = nav * gate
    paid = min(queue, cap)
    print(f"T{q}: pendiente {queue:5.1f}, límite {cap:5.1f}, pagado {paid:5.1f} "
          f"({paid / queue * 100:5.1f}% a prorrata)")
    queue -= paid
    nav -= paid
print(f"Se tardó {q} trimestres en pagar la solicitud de 30")
