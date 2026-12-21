"""5장: 약정 실험실의 슬라이더(성장률·납입 속도·수명 조정)를 하나씩
움직여 사모주식 프리셋의 J커브가 어떻게 바뀌는지 본다(가상 가정)."""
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


def lab_mk(p, g=0.0, r=0.0, l=0, C=100, N=16):   # lab 화면의 mk 와 같은 묶음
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
    calls0 = sum(max(0, -(d - k)) * 0 for k, d, _ in s)   # 화면의 calls 줄
    return {"min": lo, "by": by, "tvpi": (dist + s[-1][2]) / paid,
            "dpi": dist / paid, "calls0": calls0, "paid": paid}


rows = [("기본", {}),
        ("성장 -5%p", {"g": -0.05}), ("성장 +5%p", {"g": 0.05}),
        ("납입 -10%p", {"r": -0.10}), ("납입 +10%p", {"r": 0.10}),
        ("수명 -3년", {"l": -3}), ("수명 +3년", {"l": 3})]
print("조정          바닥  회복해  16년 TVPI  16년 DPI")
for name, kw in rows:
    m = lab_mk(PE, **kw)
    by = f"{m['by']:5d}" if m["by"] else "    -"
    print(f"{name:<11}{m['min']:7.1f} {by}  {m['tvpi']:9.2f}"
          f"  {m['dpi']:8.2f}")

m = lab_mk(PE)
print(f"\n화면 코드의 calls 값 {m['calls0']}  실제 납입 합 {m['paid']:.1f}")

# 납입 속도 안전띠: 0.05 아래·0.80 위는 잘린다
for name, r0 in (("하한 5%", 0.0), ("상한 80%", 1.0)):
    q = dict(PE, r=r0)
    m = lab_mk(q)
    print(f"r 를 {r0:.2f}로 넣으면 {name}로 묶임 -> 바닥 {m['min']:.1f}")

# 약정 단위 바꾸기: 결과는 약정에 비례한다
a, b = lab_mk(PE, C=100), lab_mk(PE, C=500)
print(f"약정 100 바닥 {a['min']:.1f}  약정 500 바닥 {b['min']:.1f}")
