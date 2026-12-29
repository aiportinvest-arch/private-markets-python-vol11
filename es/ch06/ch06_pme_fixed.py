"""Capítulo 6: traslada el modo «rendimiento anual propio» de la pantalla PME
y varía la tasa de comparación. Los flujos son el ejemplo inventado."""
import math
from datetime import date

YEAR_MS, DAY_MS = 31557600000, 86400000
ROWS = [("2019-03-31", -250), ("2020-06-30", -250), ("2021-06-30", -200),
        ("2022-06-30", 100), ("2023-06-30", 150), ("2024-06-30", 200)]
NAV, NAV_DATE = 700, "2025-12-31"


def ms(d):
    y, m, dd = map(int, d.split("-"))
    return (date(y, m, dd) - date(1970, 1, 1)).days * DAY_MS


def xirr(fl):                    # misma bisección que xirr de pcommon.js
    fl = [(t, v) for t, v in fl if v != 0]
    if not any(v < 0 for _, v in fl) or not any(v > 0 for _, v in fl):
        return None
    t0 = min(t for t, _ in fl)

    def npv(r):
        return sum(v / (1 + r) ** ((t - t0) / YEAR_MS) for t, v in fl)
    a, b = -0.9999, 20.0
    fa = npv(a)
    if fa * npv(b) > 0:
        return None
    for _ in range(200):
        m = (a + b) / 2
        fm = npv(m)
        if abs(fm) < 1e-9:
            return m
        if fa * fm < 0:
            b = m
        else:
            a, fa = m, fm
    return (a + b) / 2


def pme(rows, nav, nav_date, idx):          # pages.js líneas 341-344
    it = idx(ms(nav_date))
    fv_c = fv_d = 0.0
    fl = []
    for d, v in rows:
        f = it / idx(ms(d))
        if v < 0:
            fv_c += -v * f
        else:
            fv_d += v * f
        fl.append((ms(d), v * f))
    fl.append((ms(nav_date), nav))
    return (fv_d + nav) / fv_c, xirr(fl)


def fixed(rate, rows=ROWS):                 # rama fx, pages.js línea 336
    base = ms(sorted(rows)[0][0])
    return lambda t: math.exp(math.log(1 + rate) * (t - base) / YEAR_MS)


if __name__ == "__main__":
    irr = xirr([(ms(d), v) for d, v in ROWS] + [(ms(NAV_DATE), NAV)])
    print(f"TIR del fondo {irr * 100:.4f}%\n")
    print(" tasa compar.  KS-PME  Direct Alpha  (1+TIR)/(1+k)-1")
    for k in (0.0, 0.05, 0.08, 0.10, irr, 0.16):
        ks, da = pme(ROWS, NAV, NAV_DATE, fixed(k))
        ident = (1 + irr) / (1 + k) - 1
        print(f"{k * 100:10.2f}%  {ks:6.3f}"
              f"  {round(da * 100, 2) + 0:+10.2f}%  {ident * 100:+12.2f}%")

    print()                                  # umbral 8%, solo cambia el valor
    for nav in (500, 600, 700, 800):
        ks, da = pme(ROWS, nav, NAV_DATE, fixed(0.08))
        print(f"valor {nav}  KS-PME {ks:.3f}  Direct Alpha {da * 100:+.2f}%")

    lo, hi = 0.0, 2000.0                     # valor con KS-PME = 1
    for _ in range(60):
        m = (lo + hi) / 2
        if pme(ROWS, m, NAV_DATE, fixed(0.08))[0] < 1:
            lo = m
        else:
            hi = m
    print(f"\npara superar un umbral de 8% el valor debe ser al menos {hi:.1f}")
