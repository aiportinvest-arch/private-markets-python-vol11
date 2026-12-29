"""Chapter 21 (synthetic data): split the won result of a dollar fund stake
into a dollar result and an FX part, to illustrate the screen's FX item.
Rates and amounts are made up; no tax calculation method is imitated."""


def split(usd0, fx0, usd1, fx1):
    """Buy usd0 at rate fx0 and get usd1 back at rate fx1."""
    krw = usd1 * fx1 - usd0 * fx0
    usd_part = (usd1 - usd0) * fx0          # if the rate had not moved
    fx_part = usd1 * (fx1 - fx0)            # the rest is the FX part
    return krw, usd_part, fx_part


print("$100 put in at 1,300 won per dollar (unit: 1,000 won, made up)")
print(" USD back  exit rate | won result = USD result + FX part")
for usd1 in (90, 100, 115):
    for fx1 in (1200, 1300, 1450):
        k, u, f = split(100, 1300, usd1, fx1)
        print(f"   {usd1:5}    {fx1:6,} | {k:+8,.0f} = {u:+8,.0f}"
              f" + {f:+8,.0f}")

print("\nLost in dollars but gained in won, or the reverse")
for usd1 in (90, 100, 115):
    for fx1 in (1200, 1300, 1450):
        k, u, f = split(100, 1300, usd1, fx1)
        if (u < 0 < k) or (k < 0 < u):
            print(f"  back ${usd1}, rate {fx1:,}: USD {u:+,.0f}"
                  f" / won {k:+,.0f}")

# Several distributions: each is fixed in won at that day's rate.
calls = [(-40, 1250), (-35, 1320), (-25, 1380)]           # calls (USD, rate)
dists = [(30, 1290), (45, 1410), (50, 1350)]              # dists (USD, rate)
usd_net = sum(u for u, _ in calls + dists)
krw_net = sum(u * fx for u, fx in calls + dists)
avg_in = sum(u * fx for u, fx in calls) / sum(u for u, _ in calls)
print(f"\nMany calls and distributions: net USD {usd_net:+},\n  "
      f"net won {krw_net:+,.0f} thousand")
print(f"  All at the average call rate {avg_in:,.1f}: "
      f"{usd_net * avg_in:+,.0f} thousand won")
print(f"  Gap {krw_net - usd_net * avg_in:+,.0f} thousand won comes from dated rates")
