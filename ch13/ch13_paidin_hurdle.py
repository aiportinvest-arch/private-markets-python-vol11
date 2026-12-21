"""13장: 허들을 '약정 전체·기간 전체'에 거는 화면의 단순화와
'납입한 날부터 납입액에만' 거는 계산을 견준다. 납입 일정은 가상이다."""
from ch13_fees import fees, first_carry

C, T, HU, CA = 100.0, 10, 0.08, 0.20
FEE_YR = 2.0                                   # 해마다 약정의 2%
CALLS = {1: 20.0, 2: 20.0, 3: 20.0, 4: 20.0}   # 투자 납입(합계 80)


def paid_in():
    """연도별 납입액(관리보수 + 투자 납입). 회수는 10년 끝에 한 번."""
    return {y: FEE_YR + CALLS.get(y, 0.0) for y in range(1, T + 1)}


def hurdle_paid_in(flows):
    """연초 납입 가정: 납입한 해부터 T년 끝까지 복리한 이자."""
    return sum(c * ((1 + HU) ** (T - y + 1) - 1) for y, c in flows.items())


def carry_paid_in(m, cu=True):
    flows = paid_in()
    paid = sum(flows.values())
    P = sum(CALLS.values()) * m
    prof, H = P - paid, hurdle_paid_in(flows)
    if prof <= H or prof <= 0:
        return 0.0, P / paid, H
    carry = min(CA * prof, prof - H) if cu else CA * (prof - H)
    return carry, (P - carry) / paid, H


def first_carry_paid_in():
    lo, hi = 1.0, 4.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if carry_paid_in(mid)[0] > 0:
            hi = mid
        else:
            lo = mid
    return hi


flows = paid_in()
print("가상 납입 일정(연초 납입):",
      ", ".join(f"{y}년 {c:.0f}" for y, c in flows.items()))
print(f"납입 합계 {sum(flows.values()):.1f}")
print()
H_screen = fees()["H"]
H_paid = hurdle_paid_in(flows)
print(f"허들 금액  화면식(약정 100을 10년 복리): {H_screen:6.1f}")
print(f"허들 금액  납입일부터 납입액에만:        {H_paid:6.1f}")
print()
print(f"성과보수가 처음 생기는 총배수  화면식 {first_carry():.3f}x, "
      f"납입식 {first_carry_paid_in():.3f}x")
print()
print(" 총배수 | 화면식 성과보수 순배수 | 납입식 성과보수 순배수")
for m in [2.0, 2.2, 2.4, 2.7, 3.0, 3.5]:
    s = fees(m=m)
    c, nm, _ = carry_paid_in(m)
    print(f" {m:4.1f}x | {s['carry']:8.1f} {s['nm']:7.3f}x"
          f"     | {c:8.1f} {nm:7.3f}x")
