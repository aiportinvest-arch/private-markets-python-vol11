"""Capítulo 13: la cascada de comisiones (app/pages.js fees) en Python.
Todas las entradas son inventadas. Solo biblioteca estándar."""


def fees(C=100, T=10, mf=0.02, m=2.0, hu=0.08, ca=0.20, cu=True):
    F = min(C * 0.95, mf * C * T)        # comisiones de gestión totales
    I = C - F                            # dinero realmente invertido
    P = I * m                            # importe recuperado
    Gp = P - I                           # beneficio bruto (s/ invertido)
    prof = P - C                         # ganancia tras devolver compromiso
    H = C * ((1 + hu) ** T - 1)          # importe del hurdle
    carry = 0.0
    if prof > H and prof > 0:
        carry = min(ca * prof, prof - H) if cu else ca * (prof - H)
    net = P - C - carry
    nm = (P - carry) / C
    drag = (Gp - net) / Gp if Gp > 0 else None
    return dict(F=F, I=I, P=P, Gp=Gp, H=H, carry=carry,
                net=net, nm=nm, drag=drag)


def first_carry(lo=1.0, hi=4.0, **kw):
    """Múltiplo bruto en que el carry supera 0 por primera vez (bisección)."""
    for _ in range(60):
        mid = (lo + hi) / 2
        if fees(m=mid, **kw)["carry"] > 0:
            hi = mid
        else:
            lo = mid
    return hi


def catchup_end(**kw):
    """Múltiplo bruto en que termina el catch-up: ca*prof = prof - H."""
    base = fees(**kw)
    ca = kw.get("ca", 0.20)
    prof = base["H"] / (1 - ca)
    return (prof + kw.get("C", 100)) / base["I"]


def main():
    print("Base: compromiso 100, 10 años, comisión 2%, hurdle 8%, carry 20%")
    print(f"Importe del hurdle {fees()['H']:.1f}, invertido {fees()['I']:.1f}")
    print()
    print("  bruto  comisión     carry   b. neto  m. neto  % comis.")
    for m in [1.5, 2.0, 2.5, 2.7, 2.8, 3.0, 3.06, 3.2, 3.5]:
        r = fees(m=m)
        print(f" {m:5.2f}x  {r['F']:7.1f}  {r['carry']:7.1f}  "
              f"{r['net']:6.1f}  {r['nm']:6.3f}x  {r['drag']:6.1%}")
    print()
    a, b = first_carry(), catchup_end()
    print(f"Múltiplo bruto en que aparece el carry:   {a:.3f}x")
    print(f"Múltiplo bruto en que termina el catch-up: {b:.3f}x")
    print(f"Neto entre ambos (= 1 + hurdle/compromiso): "
          f"{1 + fees()['H'] / 100:.3f}x")
    print()
    print("Con bruto 3x, al cambiar hurdle y catch-up")
    for hu in [0.0, 0.06, 0.08, 0.10]:
        on = fees(m=3.0, hu=hu)["nm"]
        off = fees(m=3.0, hu=hu, cu=False)["nm"]
        print(f"  hurdle {hu:4.0%}: con catch-up {on:.3f}x, sin {off:.3f}x")
    print()
    print("Leer el 2% como '2% anual' o '2% en total' (bruto 2x)")
    yr = fees(m=2.0)
    tot = fees(m=2.0, mf=0.002)
    print(f"  2% anual x 10: comisión {yr['F']:.1f}, neto {yr['nm']:.3f}x")
    print(f"  2% total (0.2% anual): comisión {tot['F']:.1f}, "
          f"neto {tot['nm']:.3f}x")


if __name__ == "__main__":
    main()
