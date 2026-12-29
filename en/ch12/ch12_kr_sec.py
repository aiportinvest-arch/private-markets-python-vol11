"""Chapter 12: reread the Korean secondary-purpose partnership counts (kr.json)
and check the table's share of that year's registrations and the purpose list."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch12/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
KR = json.loads((ROOT / "data/kr.json").read_text(encoding="utf-8"))
V, F = KR["vt"], KR["fof"]

print("partnership data as of", V["asof"], "/ fund-of-funds data as of", F["asof"])
print("all partnerships", V["n"], "secondary purpose", V["sec_total"], "",
      f"committed KRW {V['sec_amt_total']:.3f} trillion")
print("year   all secondary  by count by amount")
for y, c, s, a, sa in zip(V["years"], V["count"], V["sec_count"],
                          V["amt"], V["sec_amt"]):
    if int(y) >= 2020:
        print(f"{y} {c:>5} {s:>8} {s / c * 100:8.1f}% {sa / a * 100:8.1f}%")

last = V["years"][-1]
print(f"{last} is a partial year, only through {V['asof']}")
# back out the total number of partnerships from 15.0%
y = V["years"].index("2024")
print("2024: secondary", V["sec_count"][y], "÷ 0.150 =",
      round(V["sec_count"][y] / 0.150), "/ actual total", V["count"][y])

print("purpose classes (top 8: count, committed KRW trillion):")
for name, n, amt in V["purpose"]:
    print(f"  {name:<10} {n:>5} {amt:7.3f}")
like = [p for p in V["purpose"] if p[0] in ("테일엔드", "LP지분유동화")]
print("purposes close to secondaries but filed separately:",
      ", ".join(f"{p[0]} {p[1]}" for p in like),
      "→ combined", V["sec_total"] + sum(p[1] for p in like))
print("managers with most secondary partnerships (top 3):",
      ", ".join(f"{g} {k}" for g, k in V["sec_gp"][:3]))
g = sum(k for _, k in V["sec_gp"])
print(f"the top 10 hold {g} partnerships = share of all secondaries"
      f" {g / V['sec_total'] * 100:.1f}%")
