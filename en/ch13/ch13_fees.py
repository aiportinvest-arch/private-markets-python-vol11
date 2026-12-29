"""Chapter 13: the fee waterfall (app/pages.js fees) ported to Python.
All inputs are made up. Standard library only."""


def fees(C=100, T=10, mf=0.02, m=2.0, hu=0.08, ca=0.20, cu=True):
    F = min(C * 0.95, mf * C * T)        # total management fees
    I = C - F                            # money actually invested
    P = I * m                            # proceeds
    Gp = P - I                           # gross profit (on invested)
    prof = P - C                         # profit after returning commitment
    H = C * ((1 + hu) ** T - 1)          # hurdle amount
    carry = 0.0
    if prof > H and prof > 0:
        carry = min(ca * prof, prof - H) if cu else ca * (prof - H)
    net = P - C - carry
    nm = (P - carry) / C
    drag = (Gp - net) / Gp if Gp > 0 else None
    return dict(F=F, I=I, P=P, Gp=Gp, H=H, carry=carry,
                net=net, nm=nm, drag=drag)


def first_carry(lo=1.0, hi=4.0, **kw):
    """Gross multiple at which carry first exceeds 0 (bisection)."""
    for _ in range(60):
        mid = (lo + hi) / 2
        if fees(m=mid, **kw)["carry"] > 0:
            hi = mid
        else:
            lo = mid
    return hi


def catchup_end(**kw):
    """Gross multiple where catch-up ends: ca*prof = prof - H."""
    base = fees(**kw)
    ca = kw.get("ca", 0.20)
    prof = base["H"] / (1 - ca)
    return (prof + kw.get("C", 100)) / base["I"]


def main():
    print("Defaults: commit 100, 10 years, fee 2%, hurdle 8%, carry 20%")
    print(f"Hurdle amount {fees()['H']:.1f}, invested {fees()['I']:.1f}")
    print()
    print("  gross  mgmt fee     carry  net pr.  net mult  fee share")
    for m in [1.5, 2.0, 2.5, 2.7, 2.8, 3.0, 3.06, 3.2, 3.5]:
        r = fees(m=m)
        print(f" {m:5.2f}x  {r['F']:7.1f}  {r['carry']:7.1f}  "
              f"{r['net']:6.1f}  {r['nm']:6.3f}x  {r['drag']:6.1%}")
    print()
    a, b = first_carry(), catchup_end()
    print(f"Gross multiple where carry first appears: {a:.3f}x")
    print(f"Gross multiple where catch-up ends:       {b:.3f}x")
    print(f"Net multiple in between (= 1 + hurdle/commit): "
          f"{1 + fees()['H'] / 100:.3f}x")
    print()
    print("At 3x gross, changing hurdle and catch-up")
    for hu in [0.0, 0.06, 0.08, 0.10]:
        on = fees(m=3.0, hu=hu)["nm"]
        off = fees(m=3.0, hu=hu, cu=False)["nm"]
        print(f"  hurdle {hu:4.0%}: catch-up on {on:.3f}x, off {off:.3f}x")
    print()
    print("Reading the 2% fee as '2% a year' or '2% in total' (2x gross)")
    yr = fees(m=2.0)
    tot = fees(m=2.0, mf=0.002)
    print(f"  2% a year x 10: fees {yr['F']:.1f}, net {yr['nm']:.3f}x")
    print(f"  2% in total (0.2% a year): fees {tot['F']:.1f}, "
          f"net {tot['nm']:.3f}x")


if __name__ == "__main__":
    main()
