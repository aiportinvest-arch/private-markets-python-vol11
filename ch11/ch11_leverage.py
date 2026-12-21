"""11장: 차입이 순자산 변동을 얼마나 키우는지, P/B 1 미만이
무엇을 뜻할 수 있는지 합성 숫자로 계산한다(가상의 펀드·리츠, 실제 값 아님)."""


def nav_move(gav, debt, other, asset_move):
    """총자산이 asset_move 만큼 변할 때 순자산 변화율."""
    nav0 = gav - debt - other
    nav1 = gav * (1 + asset_move) - debt - other
    return nav1 / nav0 - 1


print("합성: 총자산 100, 자산 -10% 일 때 순자산 변화")
print(" 차입  기타부채  총자산/순자산  순자산 변화")
for debt, other in ((0, 0), (15, 0), (18.9, 0), (18.9, 3.8), (40, 5),
                    (60, 5)):
    nav0 = 100 - debt - other
    print(f"{debt:5.1f} {other:8.1f} {100 / nav0:12.2f}배"
          f" {nav_move(100, debt, other, -0.10) * 100:+10.1f}%")

# 같은 구조(차입 18.9, 기타부채 3.8)에서 자산 변동 폭을 바꿔 본다
print("\n합성: 차입 18.9, 기타부채 3.8 일 때 자산 변화별 순자산 변화")
for mv in (-0.05, -0.10, -0.20, +0.05):
    print(f" 자산 {mv:+5.0%} → 순자산 {nav_move(100, 18.9, 3.8, mv):+6.1%}")

# 장부 순자산이 늦게 내려가는 리츠: 시장이 먼저 자산을 깎아 본다
print("\n합성: 장부 순자산 100, 대출 채권 400, 부채 300 인 모기지 리츠")
book_eq, loans, liab = 100.0, 400.0, 300.0
for loss in (0.00, 0.05, 0.10, 0.15):
    eq = loans * (1 - loss) - liab
    print(f"시장이 대출 {loss:4.0%} 손실을 본다면 순자산 {eq:6.1f}"
          f" → 장부 기준 P/B {eq / book_eq:4.2f}")

# 반대로 P/B 가 높은 인프라: 장부가가 오래된 원가일 때
print("\n합성: 원가 장부 100, 같은 자산의 지금 값 180, 부채 60")
book, now, debt = 100.0, 180.0, 60.0
print(f"장부 순자산 {book - debt:.0f}, 시가 기준 순자산 {now - debt:.0f},"
      f" 시가대로 거래되면 P/B {(now - debt) / (book - debt):.2f}")

# 같은 P/B 0.6 이라도 이유가 다르다: 장부가 늦은 경우 vs 시장이 틀린 경우
for why, eq_mkt in (("장부가 늦음", 60.0), ("시장이 과하게 깎음", 100.0)):
    print(f"P/B 0.60 · {why}: 장부 100, 실제 가치 {eq_mkt:.0f}"
          f" → 지금 값에 사면 실제 가치 대비 {60.0 / eq_mkt:.2f}배")
