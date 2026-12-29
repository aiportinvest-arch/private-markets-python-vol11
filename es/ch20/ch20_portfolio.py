"""Capítulo 20: lee PRESET de pages.js, pasa a Python simOne, portfolio
y rebalance, y los corre con los valores de la pantalla."""
import os
import re
import sys
from pathlib import Path

RAMP = [1, 1.32, 2, 2, 2]
KS = ["pe", "vc", "credit", "real", "sec"]
W0 = {"pe": 40, "vc": 10, "credit": 25, "real": 15, "sec": 10}


def load_preset():
    if "AIPORT_ROOT" not in os.environ:
        print("Sin el código del sitio, lea la salida guardada en ch20/out/")
        sys.exit(2)
    src = Path(os.environ["AIPORT_ROOT"]) / "app/pages.js"
    line = next(s for s in src.read_text(encoding="utf-8").splitlines()
                if s.startswith("const PRESET"))
    return {k: {kk: float(v) for kk, v in re.findall(r"(\w+): ([\d.]+)", b)}
            for k, b in re.findall(r"(\w+): \{([^}]*)\}", line)}


def sim_one(C, p, N):
    nav, unf, out = 0.0, C, []
    for y in range(1, N + 1):
        rp = RAMP[y - 1] if y <= len(RAMP) else 2
        call = min(1, p["r"] * rp) * unf if y <= 6 else 0.0
        gr = nav * (1 + p["g"])
        rd = 1 if y >= p["L"] else (y / p["L"]) ** p["B"]
        dist = min(gr, rd * gr)
        nav = gr + call - dist
        unf -= call
        out.append((dist - call, nav))
    return out


def portfolio(P, n, T=1000, W=W0, N=18):
    net, nav = [0.0] * N, [0.0] * N
    tw = sum(W.values())
    for k in KS:
        C = T * W[k] / tw / n
        for v in range(n):
            for y, (nt, nv) in enumerate(sim_one(C, P[k], N - v)):
                net[y + v] += nt
                nav[y + v] += nv
    cum, c = [], 0.0
    for x in net:
        c += x
        cum.append(c)
    mn = min(cum)
    my = cum.index(mn) + 1
    bk = next((i + 1 for i, v in enumerate(cum) if i > my and v >= 0), 0)
    return {"min": -mn, "minY": my, "bk": bk,
            "end": cum[-1] + nav[-1], "peak": max(nav)}


def rebalance(P, k, tg=500, Y=12, ov=1.0):
    p, unit, unf = P[k], [0.0] * Y, [0.0] * Y
    for v in range(Y):
        for y, (_, nv) in enumerate(sim_one(1, p, Y - v)):
            unit[y + v] += nv
        u = 1.0
        for y in range(Y - v):
            rp = RAMP[y] if y < len(RAMP) else 2
            call = min(1, p["r"] * rp) * u if y < 6 else 0.0
            u -= call
            unf[y + v] += u
    need = tg / unit[Y - 1]
    nav, un = unit[Y - 1] * need * ov, unf[Y - 1] * need * ov
    return {"an": need * ov, "nav": nav, "unf": un,
            "cum": need * ov * Y, "expo": (nav + un) / nav}


if __name__ == "__main__":
    P = load_preset()
    print("PRESET (aporte r, crecimiento g, vida L, forma de reparto B)")
    for k, v in P.items():
        print(f"  {k:7}", "  ".join(f"{kk}={vv:g}" for kk, vv in v.items()))
    print("\n[portfolio] compromiso 1,000, pesos 40/10/25/15/10, 18 años")
    print(" repar. máx. inv.  fondo recup. año 18 (ac.+valor)  valor máx.")
    for n in (1, 3, 5):
        r = portfolio(P, n)
        print(f" {n} a  {r['min']:8.1f}  A{r['minY']:<3} A{r['bk']:<3}"
              f"  {r['end']:14.1f}  {r['peak']:9.1f}")
    print("\n[rebalance] objetivo 500, 12 años, múltiplo 100%")
    print(" tipo     anual     valor  pendiente  acum.  exposición/valor")
    for k in KS:
        r = rebalance(P, k)
        print(f" {k:7} {r['an']:8.1f} {r['nav']:6.0f} {r['unf']:7.0f}"
              f" {r['cum']:8.0f}  {r['expo'] * 100:6.0f}%")
    r = rebalance(P, "pe", ov=1.3)
    print(f"\nPE con múltiplo 130%: anual {r['an']:.1f}, valor {r['nav']:.0f},\n"
          f"  pendiente {r['unf']:.0f}, exposición {r['expo'] * 100:.0f}%")
    print("\n[lab] compromiso 500, 16 años: máx. inmovilizado / vuelve >= 0")
    for k in KS:
        cum, c = [], 0.0
        for nt, _ in sim_one(500, P[k], 16):
            c += nt
            cum.append(c)
        my = cum.index(min(cum))
        by = next((i + 1 for i, v in enumerate(cum) if v >= 0 and i > my), 0)
        print(f" {k:7} {-min(cum):6.0f}  A{by}")
