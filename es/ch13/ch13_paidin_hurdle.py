"""Capítulo 13: la simplificación de la pantalla (hurdle sobre todo el
compromiso) frente al hurdle solo sobre lo aportado. Aportes inventados."""
from ch13_fees import fees, first_carry

C, T, HU, CA = 100.0, 10, 0.08, 0.20
FEE_YR = 2.0                                   # 2% del compromiso al año
CALLS = {1: 20.0, 2: 20.0, 3: 20.0, 4: 20.0}   # llamadas para invertir (80)


def paid_in():
    """Aportes por año (comisión + llamadas). Un solo reparto en el año 10."""
    return {y: FEE_YR + CALLS.get(y, 0.0) for y in range(1, T + 1)}


def hurdle_paid_in(flows):
    """Aporte a inicio de año: interés compuesto hasta el fin del año T."""
    return sum(c * ((1 + HU) ** (T - y + 1) - 1) for y, c in flows.items())


def carry_paid_in(m, cu=True):
    flows = paid_in()
    paid = sum(flows.values())
    P = sum(CALLS.values()) * m
    prof, H = P - paid, hurdle_paid_in(flows)
    if prof <= H or prof <= 0:
        return 0.0, P / paid, H
    carry = min(CA * prof, prof - H) if cu else CA * (prof - H)
    return carry, (P - carry) / paid, H


def first_carry_paid_in():
    lo, hi = 1.0, 4.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if carry_paid_in(mid)[0] > 0:
            hi = mid
        else:
            lo = mid
    return hi


flows = paid_in()
print("Calendario inventado de aportes (inicio de año):",
      ", ".join(f"a{y} {c:.0f}" for y, c in flows.items()))
print(f"Total aportado {sum(flows.values()):.1f}")
print()
H_screen = fees()["H"]
H_paid = hurdle_paid_in(flows)
print(f"Hurdle, fórmula de pantalla (100 compuesto 10 años): {H_screen:6.1f}")
print(f"Hurdle, solo sobre lo aportado desde cada fecha:     {H_paid:6.1f}")
print()
print(f"El carry aparece en: pantalla {first_carry():.3f}x, "
      f"sobre aportes {first_carry_paid_in():.3f}x")
print()
print("  bruto | pantalla: carry   neto | aportes:  carry    neto")
for m in [2.0, 2.2, 2.4, 2.7, 3.0, 3.5]:
    s = fees(m=m)
    c, nm, _ = carry_paid_in(m)
    print(f" {m:4.1f}x | {s['carry']:8.1f} {s['nm']:7.3f}x"
          f"     | {c:8.1f} {nm:7.3f}x")
