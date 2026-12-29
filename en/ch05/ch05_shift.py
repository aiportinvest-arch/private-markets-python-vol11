"""Chapter 5: move the commitment lab sliders (growth, call rate, life) one by
one and see how the J-curve of the private equity preset changes (made up)."""
RAMP = [1, 1.32, 2, 2, 2]
PE = {"r": 0.25, "g": 0.12, "L": 10, "B": 2.5}     # pages.js PRESET.pe


def sim_one(C, p, N):
    nav, unf, out = 0.0, C, []
    for y in range(1, N + 1):
        call = (min(1, p["r"] * (RAMP[y - 1] if y <= 5 else 2)) * unf
                if y <= 6 else 0)
        gr = nav * (1 + p["g"])
        rd = 1 if y >= p["L"] else (y / p["L"]) ** p["B"]
        dist = min(gr, rd * gr)
        nav = gr + call - dist
        unf -= call
        out.append((call, dist, nav))
    return out


def lab_mk(p, g=0.0, r=0.0, l=0, C=100, N=16):   # same bounds as mk in lab
    q = dict(p, g=max(0, p["g"] + g), r=min(.8, max(.05, p["r"] + r)),
             L=max(4, p["L"] + l))
    s = sim_one(C, q, N)
    cum, c = [], 0.0
    for call, dist, _ in s:
        c += dist - call
        cum.append(c)
    lo = min(cum)
    by = next((i + 1 for i, v in enumerate(cum)
               if v >= 0 and i > cum.index(lo)), 0)
    paid = sum(x[0] for x in s)
    dist = sum(x[1] for x in s)
    calls0 = sum(max(0, -(d - k)) * 0 for k, d, _ in s)   # screen calls line
    return {"min": lo, "by": by, "tvpi": (dist + s[-1][2]) / paid,
            "dpi": dist / paid, "calls0": calls0, "paid": paid}


rows = [("base", {}),
        ("growth -5pp", {"g": -0.05}), ("growth +5pp", {"g": 0.05}),
        ("calls -10pp", {"r": -0.10}), ("calls +10pp", {"r": 0.10}),
        ("life -3 yr", {"l": -3}), ("life +3 yr", {"l": 3})]
print("change        low  backyr  TVPI yr16  DPI yr16")
for name, kw in rows:
    m = lab_mk(PE, **kw)
    by = f"{m['by']:5d}" if m["by"] else "    -"
    print(f"{name:<11}{m['min']:7.1f} {by}  {m['tvpi']:9.2f}"
          f"  {m['dpi']:8.2f}")

m = lab_mk(PE)
print(f"\ncalls in screen code {m['calls0']}  actual total called {m['paid']:.1f}")

# call-rate bounds: below 0.05 and above 0.80 are clipped
for name, r0 in (("floor 5%", 0.0), ("cap 80%", 1.0)):
    q = dict(PE, r=r0)
    m = lab_mk(q)
    print(f"r set to {r0:.2f} is held at the {name} -> low {m['min']:.1f}")

# changing the commitment unit: results scale with commitment
a, b = lab_mk(PE, C=100), lab_mk(PE, C=500)
print(f"commitment 100 low {a['min']:.1f}  commitment 500 low {b['min']:.1f}")
