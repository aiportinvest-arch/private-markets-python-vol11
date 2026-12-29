"""Capítulo 5: mueve uno a uno los controles del laboratorio (crecimiento, ritmo,
vida) y mira cómo cambia la curva J del preajuste de capital privado."""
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


def lab_mk(p, g=0.0, r=0.0, l=0, C=100, N=16):   # mismos topes que mk de lab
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
    calls0 = sum(max(0, -(d - k)) * 0 for k, d, _ in s)   # línea calls
    return {"min": lo, "by": by, "tvpi": (dist + s[-1][2]) / paid,
            "dpi": dist / paid, "calls0": calls0, "paid": paid}


rows = [("base", {}),
        ("crec. -5pp", {"g": -0.05}), ("crec. +5pp", {"g": 0.05}),
        ("ritmo -10pp", {"r": -0.10}), ("ritmo +10pp", {"r": 0.10}),
        ("vida -3 a.", {"l": -3}), ("vida +3 a.", {"l": 3})]
print("cambio        mín  vuelve  TVPI a16   DPI a16")
for name, kw in rows:
    m = lab_mk(PE, **kw)
    by = f"{m['by']:5d}" if m["by"] else "    -"
    print(f"{name:<11}{m['min']:7.1f} {by}  {m['tvpi']:9.2f}"
          f"  {m['dpi']:8.2f}")

m = lab_mk(PE)
print(f"\ncalls en el código {m['calls0']}  total aportado real {m['paid']:.1f}")

# topes del ritmo: por debajo de 0.05 y sobre 0.80 se recorta
for name, r0 in (("mínimo 5%", 0.0), ("tope 80%", 1.0)):
    q = dict(PE, r=r0)
    m = lab_mk(q)
    print(f"r = {r0:.2f} queda en el {name} -> mínimo {m['min']:.1f}")

# cambiar la unidad: los resultados son proporcionales
a, b = lab_mk(PE, C=100), lab_mk(PE, C=500)
print(f"compromiso 100 mín {a['min']:.1f}  compromiso 500 mín {b['min']:.1f}")
