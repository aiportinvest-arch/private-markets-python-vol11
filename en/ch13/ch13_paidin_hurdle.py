"""Chapter 13: the screen's simplification (hurdle on the whole commitment
for the whole term) against a hurdle on paid-in money only. Made-up calls."""
from ch13_fees import fees, first_carry

C, T, HU, CA = 100.0, 10, 0.08, 0.20
FEE_YR = 2.0                                   # 2% of commitment a year
CALLS = {1: 20.0, 2: 20.0, 3: 20.0, 4: 20.0}   # investment calls (80)


def paid_in():
    """Paid in by year (fees + calls). One distribution at end of year 10."""
    return {y: FEE_YR + CALLS.get(y, 0.0) for y in range(1, T + 1)}


def hurdle_paid_in(flows):
    """Paid at start of year: interest compounded to the end of year T."""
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
print("Made-up call schedule (start of year):",
      ", ".join(f"y{y} {c:.0f}" for y, c in flows.items()))
print(f"Total paid in {sum(flows.values()):.1f}")
print()
H_screen = fees()["H"]
H_paid = hurdle_paid_in(flows)
print(f"Hurdle, screen formula (100 compounded 10 years): {H_screen:6.1f}")
print(f"Hurdle, on paid-in money from each call date:     {H_paid:6.1f}")
print()
print(f"Carry first appears at: screen {first_carry():.3f}x, "
      f"paid-in {first_carry_paid_in():.3f}x")
print()
print("  gross | screen:  carry     net | paid-in: carry     net")
for m in [2.0, 2.2, 2.4, 2.7, 3.0, 3.5]:
    s = fees(m=m)
    c, nm, _ = carry_paid_in(m)
    print(f" {m:4.1f}x | {s['carry']:8.1f} {s['nm']:7.3f}x"
          f"     | {c:8.1f} {nm:7.3f}x")
