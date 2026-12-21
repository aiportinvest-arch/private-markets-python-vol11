"""21장 (합성 자료): 납입이 끝나기 전에 과세 소득이 오면 세금용 현금이 얼마 필요한가.
화면 점검표 3번("세금용 현금을 따로 둔다")을 숫자로 감 잡기 위한 장난감 모형이다.
펀드 현금흐름은 화면의 사모주식 가정(simOne)을 쓰고, 과세 소득은
'그해 늘어난 평가이익의 일정 비율이 배분된다'고 가정한다.
세율·배분 비율은 모두 가상의 값이며 어떤 나라의 실제 세율도 아니다."""

RAMP = [1, 1.32, 2, 2, 2]
PE = {"r": 0.25, "g": 0.12, "L": 10, "B": 2.5}


def flows(C, p, N):
    """해마다 (납입, 분배, 평가이익 증가) 를 돌려준다."""
    nav, unf, out = 0.0, C, []
    for y in range(1, N + 1):
        rp = RAMP[y - 1] if y <= len(RAMP) else 2
        call = min(1, p["r"] * rp) * unf if y <= 6 else 0.0
        gain = nav * p["g"]
        gr = nav + gain
        rd = 1 if y >= p["L"] else (y / p["L"]) ** p["B"]
        dist = min(gr, rd * gr)
        nav = gr + call - dist
        unf -= call
        out.append((call, dist, gain))
    return out


def tax_cash(C=100.0, share=0.5, rate=0.25, N=14):
    """share: 평가이익 중 그해 과세 소득으로 배분되는 비율(가정)
    rate: 가상의 세율. extra: 세금 때문에 밖에서 더 꺼낸 돈."""
    rows, extra = [], 0.0
    for y, (call, dist, gain) in enumerate(flows(C, PE, N), 1):
        tax = gain * share * rate
        before = max(0.0, call - dist)          # 세금 없을 때 꺼낼 돈
        after = max(0.0, call + tax - dist)     # 세금까지 낼 때 꺼낼 돈
        extra += after - before
        rows.append((y, call, dist, tax, after - before))
    return rows, extra


rows, extra = tax_cash()
print("약정 100, 사모주식 가정, 배분 비율 50%, 가상 세율 25%")
print(" 연차  납입   분배   순현금   세금  세금 때문에 더 꺼냄")
for y, call, dist, tax, ex in rows[:8]:
    print(f"  {y:2}  {call:5.1f}  {dist:5.1f}  {dist - call:+6.1f}"
          f"  {tax:5.2f}  {ex:8.2f}")
tot = sum(r[3] for r in rows)
print(f"\n14년 세금 합계 {tot:.2f} 중 밖에서 더 꺼낸 돈 {extra:.2f} "
      f"({extra / tot:.0%})")
yrs = [r[0] for r in rows if r[4] > 1e-9]
print(f"세금을 밖에서 메운 해: {', '.join(map(str, yrs))}년차")

print("\n배분 비율·세율을 바꾸면 (밖에서 더 꺼낸 돈, 약정 100 기준)")
print(" 배분\\세율   15%    25%    35%")
for share in (0.3, 0.5, 0.8):
    cells = [tax_cash(share=share, rate=r)[1] for r in (0.15, 0.25, 0.35)]
    print(f"   {share:3.0%}   " + "  ".join(f"{c:5.2f}" for c in cells))
