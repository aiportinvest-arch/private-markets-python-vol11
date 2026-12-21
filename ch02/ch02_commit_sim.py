"""2장: 약정·납입 시뮬레이터(pages.js:386-394 의 simulate)를 파이썬으로 옮긴다.
슬라이더 기본값(약정 100, 12년, 첫해 25%, 성장 10%, 수명 10년, 모양 2.5)을 넣는다.
가상의 가정이며 실제 펀드 자료가 아니다. 표준 라이브러리만 쓴다."""
from decimal import Decimal, ROUND_HALF_UP

RAMP = [1, 1.32, 2, 2, 2]


def simulate(C=100, N=12, r0=0.25, gr=0.10, L=10, B=2.5):
    nav, unf, cum, rows = 0.0, float(C), 0.0, []
    for y in range(1, N + 1):
        k = RAMP[y - 1] if y - 1 < len(RAMP) else 2          # ramp[y-1] ?? 2
        rc = min(1, r0 * k)
        call = rc * unf if y <= 6 else 0.0
        grown = nav * (1 + gr)
        rd = 1 if y >= L else (y / L) ** B
        dist = min(grown, rd * grown)
        nav = grown + call - dist
        unf -= call
        cum += dist - call
        rows.append(dict(y=y, call=call, dist=dist, nav=nav,
                         net=dist - call, cum=cum, unf=unf))
    return rows


def half_up(x, d=1):                     # 화면(Intl.NumberFormat)과 같은 반올림
    q = Decimal(1).scaleb(-d)
    return str(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))


rows = simulate()
print(" 연도   납입   분배  평가금액    누적  미납입  위험노출")
for r in rows:
    print(f"{r['y']:4d} {r['call']:6.1f} {r['dist']:6.1f} {r['nav']:8.1f}"
          f" {r['cum']:+7.1f} {half_up(r['unf']):>6s}"
          f" {r['nav'] + r['unf']:8.1f}")

paid = sum(r["call"] for r in rows)
low = min(rows, key=lambda r: r["cum"])
first_pos = next(r["y"] for r in rows if r["cum"] > 0)
peak = max(rows, key=lambda r: r["nav"] + r["unf"])
print(f"\n납입 합계 {paid:.1f}, 분배 합계 {sum(r['dist'] for r in rows):.1f}")
print(f"누적 바닥 {low['y']}년차 {low['cum']:.1f}, 처음 플러스 {first_pos}년차")
print(f"위험 노출(평가금액+미납입) 최대 {peak['y']}년차"
      f" {peak['nav'] + peak['unf']:.1f}")

for upto in (4, 12):                      # 화면의 연도별 재생 KPI
    u = rows[:upto]
    c = sum(r["call"] for r in u)
    d = sum(r["dist"] for r in u)
    print(f"{upto:2d}년차까지: 납입 {c:.1f} 분배 {d:.1f}"
          f" DPI {d / c:.2f}x TVPI {(d + u[-1]['nav']) / c:.2f}x")

u2 = rows[1]["unf"]
print(f"\n2년차 미납입 원값 {u2!r}")
print(f"  파이썬 f'{{:.1f}}' -> {u2:.1f}  반올림 올림 -> {half_up(u2)}")

ten = rows[:10]                           # 약정 1억 원 = 100 단위
avg_nav = sum(r["nav"] for r in ten) / 10 * 1e6
avg_unf = sum(r["unf"] for r in ten) / 10 * 1e6
print(f"약정 1억 원, 10년 평균 평가금액 {avg_nav:,.0f}원"
      f" 평균 미납입 {avg_unf:,.0f}원")

for n in (8, 16):
    print(f"기간 {n}년: 마지막 미납입 {simulate(N=n)[-1]['unf']:.2f}")
