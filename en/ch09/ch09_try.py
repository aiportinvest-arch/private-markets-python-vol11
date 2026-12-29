# ch09_try.py - Chapter 9, try it yourself (synthetic data).
# (1) The larger gross ÷ net (L), the more an asset drop hits net assets.
#     A simple sum ignoring other liabilities, fees and derivatives.
# (2) The same 'net assets x2.29' can come from different mixes of return
#     and inflow, shown with synthetic paths.
# (3) With a quarterly redemption gate, how many quarters a request takes.
# All numbers are assumptions, not real funds.

# (1) net change = L x asset change (debt held fixed)
print("L (gross÷net)     asset -5% -10%   -20%")
for name, L in (("VC 1.04", 1.04), ("PE 1.10", 1.10),
                ("Hedge 2.41", 2.41), ("Securit. 2.78", 2.78)):
    row = [L * x for x in (-5, -10, -20)]
    print(f"{name:14s}" + "".join(f"{v:7.1f}%" for v in row))
print("If L exceeds 1/0.2 = 5, a -20% asset drop wipes out net assets:",
      round(1 / 0.20, 1))

# (2) Paths that multiply net assets by 2.29 over 51 quarters (2013Q1→2025Q4)
Q = 51
target = 2.29
def path(r_q):
    """Take quarterly return r_q; fill the rest with a net inflow rate f."""
    f = target ** (1 / Q) / (1 + r_q) - 1
    nav, ret_only = 100.0, 100.0
    for _ in range(Q):
        nav *= (1 + r_q) * (1 + f)
        ret_only *= 1 + r_q
    return f, nav, ret_only
for r in (0.005, 0.015, 0.025):
    f, nav, ro = path(r)
    print(f"return {r*100:.1f}%/qtr, inflow {f*100:+.2f}%/qtr → net "
          f"x{nav/100:.2f} (returns alone x{ro/100:.2f})")

# (3) Gate 10% of net assets per quarter; 30% asks to redeem at once
nav, queue, gate = 100.0, 30.0, 0.10
q = 0
while queue > 1e-9:
    q += 1
    cap = nav * gate
    paid = min(queue, cap)
    print(f"Q{q}: pending {queue:5.1f}, cap {cap:5.1f}, paid {paid:5.1f} "
          f"({paid / queue * 100:5.1f}% pro rata)")
    queue -= paid
    nav -= paid
print(f"It took {q} quarters to pay the whole request of 30")
