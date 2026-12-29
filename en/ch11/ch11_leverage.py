"""Chapter 11: how much borrowing magnifies NAV moves, and what a P/B below 1
can mean, with synthetic numbers (invented funds and REITs, not real values)."""


def nav_move(gav, debt, other, asset_move):
    """Change in NAV when gross assets change by asset_move."""
    nav0 = gav - debt - other
    nav1 = gav * (1 + asset_move) - debt - other
    return nav1 / nav0 - 1


print("Synthetic: gross assets 100, NAV change when assets fall 10%")
print(" debt    other      GAV/NAV    NAV chg")
for debt, other in ((0, 0), (15, 0), (18.9, 0), (18.9, 3.8), (40, 5),
                    (60, 5)):
    nav0 = 100 - debt - other
    print(f"{debt:5.1f} {other:8.1f} {100 / nav0:12.2f}x"
          f" {nav_move(100, debt, other, -0.10) * 100:+10.1f}%")

# same structure (debt 18.9, other 3.8), different asset moves
print("\nSynthetic: debt 18.9, other 3.8, NAV change by asset move")
for mv in (-0.05, -0.10, -0.20, +0.05):
    print(f" assets {mv:+5.0%} → NAV {nav_move(100, 18.9, 3.8, mv):+6.1%}")

# a REIT whose book equity is slow to fall: the market marks down first
print("\nSynthetic mortgage REIT: book equity 100, loans 400, debt 300")
book_eq, loans, liab = 100.0, 400.0, 300.0
for loss in (0.00, 0.05, 0.10, 0.15):
    eq = loans * (1 - loss) - liab
    print(f"if the market sees {loss:4.0%} loan loss, equity {eq:6.1f}"
          f" → P/B on book {eq / book_eq:4.2f}")

# the opposite, high-P/B infrastructure: book is old cost
print("\nSynthetic: cost book 100, value of the same assets now 180, debt 60")
book, now, debt = 100.0, 180.0, 60.0
print(f"book equity {book - debt:.0f}, market-value equity {now - debt:.0f},"
      f" P/B if traded at market {(now - debt) / (book - debt):.2f}")

# same P/B 0.6, different reasons: late books vs a mistaken market
for why, eq_mkt in (("books are late", 60.0), ("market cut too far", 100.0)):
    print(f"P/B 0.60 · {why}: book 100, true value {eq_mkt:.0f}"
          f" → paid {60.0 / eq_mkt:.2f}x true value")
