# ch07_try.py - Chapter 7, try it yourself (synthetic data).
# Copies pct, q3 (None below 5 observations) and the vintage buckets BUCK
# from build_data.py and splits the IRR quartiles of 60 invented buyout
# funds into 'all' and 'mature' (vintage 2020 or earlier).
# Every number is random synthetic data, not a real fund.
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
    v = 2006 + int(20 * rng.random() ** 0.6)   # tilt to recent vintages
    age = ASOF - v
    final = rng.gauss(13.0, 6.0)          # IRR once mature (assumed)
    # J-curve assumption: funds under 4 years are pulled down
    j = -16.0 * max(0, 4 - age) / 4
    noise = rng.gauss(0, 3.0) * (1 + max(0, 6 - age) / 3)
    funds.append((v, round(final + j + noise, 1)))

all_irr = [x for _, x in funds]
mat_irr = [x for v, x in funds if v <= 2020]
print(f"{len(funds)} funds ({len(mat_irr)} mature, 2021 or later "
      f"{len(funds) - len(mat_irr)})")
print("all    IRR quartiles [25, 50, 75]:", q3(all_irr))
print("mature IRR quartiles [25, 50, 75]:", q3(mat_irr))
print()
print("vintage     n  median")
for b, lo, hi in BUCK:
    xs = [x for v, x in funds if lo <= v <= hi]
    q = q3(xs)
    med = f"{q[1]:6.1f}" if q else " blank"
    print(f"{b:9s} {len(xs):4d}  {med}")
print()
# sample threshold: four observations give None
print("q3 of a 4-fund bucket:", q3([10.0, 12.0, 14.0, 16.0]))
print("q3 of a 5-fund bucket:", q3([10.0, 12.0, 14.0, 16.0, 18.0]))
# swap the check order: where does a 'Growth Credit' name go?
name = "Zeta Growth Credit Fund"
order_site = ["credit", "growth"]
order_alt = ["growth", "credit"]
hit = {"credit": "Credit" in name, "growth": "Growth" in name}
print("site order →", next(k for k in order_site if hit[k]),
      "/ swapped order →", next(k for k in order_alt if hit[k]))
