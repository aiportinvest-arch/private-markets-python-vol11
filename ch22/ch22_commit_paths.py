"""22장: 약정·납입 시뮬레이터를 파이썬으로 옮겨 성향 A·C의 숫자를 다시 낸다.
합성 자료(가정)만 쓴다. 표준 라이브러리만 필요하다.
옮긴 곳: app/pages.js 의 commit() 안 simulate()."""


def simulate(C=100, N=12, R=25, G=10.0, L=10, B=2.5):
    r0, gr, ramp = R / 100, G / 100, [1, 1.32, 2, 2, 2]
    nav, unf, cum, rows = 0.0, float(C), 0.0, []
    for y in range(1, N + 1):
        rc = min(1, r0 * (ramp[y - 1] if y - 1 < len(ramp) else 2))
        call = rc * unf if y <= 6 else 0.0
        grown = nav * (1 + gr)
        rd = 1 if y >= L else (y / L) ** B
        dist = min(grown, rd * grown)
        nav = grown + call - dist
        unf -= call
        cum += dist - call
        rows.append(dict(y=y, call=call, dist=dist, nav=nav, cum=cum, unf=unf))
    return rows


def summary(rows):
    low = min(rows, key=lambda r: r["cum"])
    up = next((r["y"] for r in rows if r["cum"] > 1e-9), None)
    return low["y"], low["cum"], up, rows[9]["cum"], rows[-1]["unf"]


rows = simulate()
print("1) 기본값(약정 100, 12년, 첫해 25%, 성장 10%, 수명 10년, 모양 2.5)")
print("  연차   납입   분배  평가금액    누적  미납")
for r in rows:
    print(f"  {r['y']:>4} {r['call']:6.1f} {r['dist']:6.1f} {r['nav']:9.1f}"
          f" {r['cum']:7.1f} {r['unf']:5.1f}")
ly, lc, up, c10, unf = summary(rows)
print(f"  바닥 {ly}년차 {lc:.1f}, 누적 플러스 {up}년차, 10년차 {c10:.1f},"
      f" 끝까지 안 낸 약정 {unf:.1f}")

print("\n2) 성향 A: 약정 2,000만 원(1 = 20만 원)으로 가정 바꾸기")
CASES = [("기본값", {}), ("성장 0%", {"G": 0}), ("성장 5%", {"G": 5}),
         ("성장 15%", {"G": 15}), ("모양 1", {"B": 1}), ("모양 4", {"B": 4})]
for name, kw in CASES:
    ly, lc, up, c10, _ = summary(simulate(**kw))
    upt = f"{up}년차" if up else "못 넘음"
    end = round(c10 * 20)          # -0 이 찍히지 않게 정수로 반올림
    print(f"  {name:6s} 바닥 {ly}년차 {lc * 20:7,.0f}만 원  플러스 {upt:5s}"
          f"  10년차 {end:+7,d}만 원")

print("\n3) 성향 C: 약정 5,000만 원(1 = 50만 원)의 순현금 달력, 생활비 1,000만 원")
for r in rows[:10]:
    net = (r["dist"] - r["call"]) * 50
    ok = "예" if net >= 1000 else ("일부" if net > 0 else "아니요")
    print(f"  {r['y']:>2}년차 순현금 {net:+7,.0f}만 원  누적 {r['cum'] * 50:+7,.0f}"
          f"만 원  {ok}")
half = sum(r["dist"] for r in rows) / 2
acc, yh = 0.0, None
for r in rows:
    acc += r["dist"]
    if yh is None and acc >= half:
        yh = r["y"]
print(f"  분배 합계의 절반이 채워지는 해: {yh}년차")
r5 = rows[4]
print(f"  5년차 평가금액 {r5['nav']:.1f} → {r5['nav'] * 50:,.0f}만 원,"
      f" 할인 10%면 {r5['nav'] * 45:,.0f}만 원, 20%면 {r5['nav'] * 40:,.0f}만 원")

