"""Chapter 1: three illusions in reading growth rates, on synthetic data.
(1) A 3-year average is a geometric mean, not an arithmetic one.
(2) A total of filed values also grows when new funds start filing.
(3) Once-a-year jumps look like stall-and-surge when compared quarter on quarter.
All numbers are synthetic (not real fund data). Standard library only."""
import random

# (1) three yearly changes -> 3-year average
r = [0.12, -0.03, 0.20]
prod = 1.0
for x in r:
    prod *= 1 + x
geo = prod ** (1 / 3) - 1
ari = sum(r) / len(r)
print("[1] three yearly changes", [f"{x:+.0%}" for x in r])
print(f"    cumulative multiple {prod:.4f}")
print(f"    geometric mean (the screen's 3-year method) {geo:.2%}")
print(f"    arithmetic mean {ari:.2%}  gap {ari - geo:.2%}p")
# comparing with the value 12 quarters back, as the screen does, gives the same
nav0 = 100.0
nav12 = nav0 * prod
print(f"    (nav12 / nav0)^(1/3) - 1 = {(nav12 / nav0) ** (1 / 3) - 1:.2%}")

# (2) same funds grew 5%: how much does the total grow once new filers join?
random.seed(7)
old = [random.uniform(0.5, 1.5) for _ in range(100)]     # funds present last year
tot0 = sum(old)
grown = [v * 1.05 for v in old]                          # same funds grow 5%
new = [random.uniform(0.5, 1.5) for _ in range(12)]      # first filing this year
tot1 = sum(grown) + sum(new)
print("\n[2] 100 synthetic funds + 12 first-time filers this year")
print(f"    last year total {tot0:.1f}, this year total {tot1:.1f}")
print(f"    1-year change of the filed total {tot1 / tot0 - 1:+.1%}")
print(f"    1-year change, same funds only {sum(grown) / tot0 - 1:+.1%}")
print(f"    source of the gap: new filers {sum(new):.1f}"
      f" = {sum(new) / tot0:.1%} of last year's total")


# (3) steps of +10% only in Q4: previous quarter vs four quarters back
nav = [100.0]
for i in range(1, 12):                            # 3 years = 12 quarters
    nav.append(nav[-1] * (1.10 if i % 4 == 3 else 1.0))
qoq = [nav[i] / nav[i - 1] - 1 for i in range(1, 12)]
yoy = [nav[i] / nav[i - 4] - 1 for i in range(4, 12)]
print("\n[3] step data (+10% every Q4)")
print("    vs previous quarter:", " ".join(f"{x:.0%}" for x in qoq))
print("    vs 4 quarters back :", " ".join(f"{x:.0%}" for x in yoy))
