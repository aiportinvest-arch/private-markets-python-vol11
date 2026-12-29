"""Chapter 21 (synthetic data): if taxable income arrives before calls end,
how much tax cash is needed? A toy model for item 3 of the screen checklist.
Fund cash flows use the screen's private equity assumption (simOne); taxable
income is assumed to be a fixed share of that year's gain in value.
Tax rate and share are made up; they are no country's real rates."""

RAMP = [1, 1.32, 2, 2, 2]
PE = {"r": 0.25, "g": 0.12, "L": 10, "B": 2.5}


def flows(C, p, N):
    """Return (call, distribution, gain in value) for each year."""
    nav, unf, out = 0.0, C, []
    for y in range(1, N + 1):
        rp = RAMP[y - 1] if y <= len(RAMP) else 2
        call = min(1, p["r"] * rp) * unf if y <= 6 else 0.0
        gain = nav * p["g"]
        gr = nav + gain
        rd = 1 if y >= p["L"] else (y / p["L"]) ** p["B"]
        dist = min(gr, rd * gr)
        nav = gr + call - dist
        unf -= call
        out.append((call, dist, gain))
    return out


def tax_cash(C=100.0, share=0.5, rate=0.25, N=14):
    """share: part of the gain allocated as taxable income (assumed)
    rate: made-up tax rate. extra: cash pulled from outside for tax."""
    rows, extra = [], 0.0
    for y, (call, dist, gain) in enumerate(flows(C, PE, N), 1):
        tax = gain * share * rate
        before = max(0.0, call - dist)          # cash needed without tax
        after = max(0.0, call + tax - dist)     # cash needed with tax
        extra += after - before
        rows.append((y, call, dist, tax, after - before))
    return rows, extra


rows, extra = tax_cash()
print("Commitment 100, PE assumption, share 50%, made-up tax 25%")
print(" year  call   dist   net      tax   extra cash for tax")
for y, call, dist, tax, ex in rows[:8]:
    print(f"  {y:2}  {call:5.1f}  {dist:5.1f}  {dist - call:+6.1f}"
          f"  {tax:5.2f}  {ex:8.2f}")
tot = sum(r[3] for r in rows)
print(f"\n14-year tax {tot:.2f}; extra cash from outside {extra:.2f} "
      f"({extra / tot:.0%})")
yrs = [r[0] for r in rows if r[4] > 1e-9]
print(f"Years where tax came from outside: {', '.join(map(str, yrs))}")

print("\nVarying share and rate (extra cash, per commitment of 100)")
print(" share\\rate  15%    25%    35%")
for share in (0.3, 0.5, 0.8):
    cells = [tax_cash(share=share, rate=r)[1] for r in (0.15, 0.25, 0.35)]
    print(f"   {share:3.0%}   " + "  ".join(f"{c:5.2f}" for c in cells))
