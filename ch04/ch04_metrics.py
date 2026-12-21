"""4장: 성과 계산기의 cfCalc·xirr 를 파이썬으로 옮겨 민감도를 본다.
예시 현금흐름은 계산기 화면의 가상 예시와 같다(실제 펀드가 아니다)."""
from datetime import date

YEAR_MS = 31557600000          # 365.25일을 밀리초로
DAY_MS = 86400000


def ms(d):
    y, m, dd = map(int, d.split("-"))
    return (date(y, m, dd) - date(1970, 1, 1)).days * DAY_MS


def xirr(flows, year_ms=YEAR_MS):
    fl = [(t, v) for t, v in flows if v != 0]
    if (len(fl) < 2 or not any(v < 0 for _, v in fl)
            or not any(v > 0 for _, v in fl)):
        return None
    t0 = min(t for t, _ in fl)

    def npv(r):
        return sum(v / (1 + r) ** ((t - t0) / year_ms) for t, v in fl)
    a, b = -0.9999, 20.0
    fa, fb = npv(a), npv(b)
    if fa * fb > 0:
        return None
    for _ in range(200):
        m = (a + b) / 2
        fm = npv(m)
        if abs(fm) < 1e-9:
            return m
        if fa * fm < 0:
            b, fb = m, fm
        else:
            a, fa = m, fm
    return (a + b) / 2


def cf_calc(rows, nav, nav_date, year_ms=YEAR_MS):
    rows = [r for r in rows if r[0] and r[1] != 0]
    paid = -sum(v for _, v in rows if v < 0)
    dist = sum(v for _, v in rows if v > 0)
    fl = [(ms(d), v) for d, v in rows]
    if nav > 0 and nav_date:
        fl.append((ms(nav_date), nav))
    return {"tvpi": (dist + nav) / paid, "dpi": dist / paid,
            "rvpi": nav / paid, "irr": xirr(fl, year_ms)}


ROWS = [("2019-03-31", -250), ("2020-06-30", -250), ("2021-06-30", -200),
        ("2022-06-30", 100), ("2023-06-30", 150), ("2024-06-30", 200)]


def shift(rows, years):          # 분배(+) 날짜만 years 해 옮긴다
    return [(f"{int(d[:4]) + years}{d[4:]}" if v > 0 else d, v)
            for d, v in rows]


def show(name, r):
    irr = ("  None" if r["irr"] is None
           else f"{round(r['irr'] * 100, 2) + 0:6.2f}%")
    print(f"TVPI {r['tvpi']:.3f}  DPI {r['dpi']:.3f}  "
          f"RVPI {r['rvpi']:.3f}  IRR {irr}  {name}")


if __name__ == "__main__":
    show("기본(평가 700)", cf_calc(ROWS, 700, "2025-12-31"))
    show("평가 600", cf_calc(ROWS, 600, "2025-12-31"))
    show("평가 800", cf_calc(ROWS, 800, "2025-12-31"))
    show("분배 1년 빨리", cf_calc(shift(ROWS, -1), 700, "2025-12-31"))
    show("분배 1년 늦게", cf_calc(shift(ROWS, 1), 700, "2025-12-31"))
    show("평가 0", cf_calc(ROWS, 0, "2025-12-31"))
    only_calls = [r for r in ROWS if r[1] < 0]
    show("분배 없음", cf_calc(only_calls, 700, "2025-12-31"))
    show("분배·평가 0", cf_calc(only_calls, 0, "2025-12-31"))

    base = cf_calc(ROWS, 700, "2025-12-31")["irr"]
    x365 = cf_calc(ROWS, 700, "2025-12-31", 365 * DAY_MS)["irr"]
    print(f"\n해 길이 365.25일 {base * 100:.4f}%  365일 {x365 * 100:.4f}%")

    two = [(ms("2021-01-01"), -100), (ms("2022-01-01"), 230),
           (ms("2023-01-01"), -132)]
    t0 = two[0][0]
    for r in (0.05, 0.10, 0.15, 0.20, 0.25):
        npv = sum(v / (1 + r) ** ((t - t0) / YEAR_MS) for t, v in two)
        print(f"근 두 개 흐름  r={r:.2f}  NPV {npv:+.4f}")
    print("근 두 개 흐름의 xirr:", xirr(two))
