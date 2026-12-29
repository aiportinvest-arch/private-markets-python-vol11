# ch08_try.py - Chapter 8, try it yourself (synthetic data).
# (1) Compare mean, median and 25-75% range of a right-skewed distribution
#     (venture-like) with a symmetric one (buyout-like).
# (2) See how far the mean falls when blank Form D amounts are filled
#     with 0 (the `or 0.0` in build_data.py).
# (3) See the median DPI become 0 when only young vintages are pooled.
# All random synthetic data; no real fund or filing values.
import numpy as np

rng = np.random.default_rng(8)
def q3(a):
    return np.percentile(a, [25, 50, 75])   # linear, same as the site's pct

# (1) 54 draws each
vc = np.expm1(rng.normal(0.15, 0.6, 54)) * 35       # long right tail
bo = rng.normal(13.0, 7.0, 54)                          # symmetric
for name, a in (("VC-like", vc), ("buyout-like", bo)):
    p = q3(a)
    print(f"{name:11s} mean {a.mean():6.1f}%  median {p[1]:6.1f}%  "
          f"range {p[0]:6.1f}~{p[2]:6.1f}% (width {p[2] - p[0]:5.1f}pp)")
top5 = np.sort(vc)[-5:]
print(f"VC-like top 5 mean {top5.mean():.1f}%, other 49 mean "
      f"{np.sort(vc)[:-5].mean():.1f}%")

# (2) 1,000 filings; amounts (USD millions) are log-normal.
#     Assume 30% of the amount cells are blank.
sold = np.exp(rng.normal(1.0, 1.2, 1000))
blank = rng.random(1000) < 0.30
filled0 = np.where(blank, 0.0, sold)                    # the site's way
print()
print(f"true mean of all filings     {sold.mean():.2f}M")
print(f"mean with blanks as zeros    {filled0.mean():.2f}M "
      f"(divisor {len(filled0)})")
print(f"mean without blanks          {sold[~blank].mean():.2f}M "
      f"(divisor {int((~blank).sum())})")

# (3) DPI: assume when distributions start, by fund age
ages = np.concatenate([rng.integers(0, 4, 48), rng.integers(10, 18, 6)])
grown = np.clip(rng.normal(0.25 * ages - 1.5, 0.6), 0, None)
dpi = np.where(ages < 5, 0.0, grown)
dpi = np.where((ages >= 3) & (ages < 5), 0.01, dpi)
print()
print(f"{len(ages)} funds, {int((ages <= 4).sum())} aged 4 years or less")
print("all funds  DPI quartiles [25, 50, 75]:", np.round(q3(dpi), 2))
print("10y+ funds DPI quartiles             :", np.round(q3(dpi[ages >= 10]), 2))
