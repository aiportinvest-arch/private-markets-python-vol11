"""Capítulo 11: cuánto amplifica la deuda los cambios del patrimonio, y qué puede
significar un P/B menor que 1, con cifras sintéticas (fondos y REIT inventados)."""


def nav_move(gav, debt, other, asset_move):
    """Cambio del patrimonio neto cuando los activos brutos cambian asset_move."""
    nav0 = gav - debt - other
    nav1 = gav * (1 + asset_move) - debt - other
    return nav1 / nav0 - 1


print("Sintético: activos 100, cambio del patrimonio si caen 10%")
print("deuda    otros  activos/neto   cambio")
for debt, other in ((0, 0), (15, 0), (18.9, 0), (18.9, 3.8), (40, 5),
                    (60, 5)):
    nav0 = 100 - debt - other
    print(f"{debt:5.1f} {other:8.1f} {100 / nav0:12.2f}x"
          f" {nav_move(100, debt, other, -0.10) * 100:+10.1f}%")

# misma estructura (deuda 18.9, otros 3.8), distintos movimientos
print("\nSintético: deuda 18.9, otros 3.8, cambio del patrimonio")
for mv in (-0.05, -0.10, -0.20, +0.05):
    print(f" activos {mv:+5.0%} → neto {nav_move(100, 18.9, 3.8, mv):+6.1%}")

# un REIT cuyo patrimonio contable baja tarde: el mercado rebaja antes
print("\nREIT hipotecario sintético: patrimonio 100, préstamos 400, deuda 300")
book_eq, loans, liab = 100.0, 400.0, 300.0
for loss in (0.00, 0.05, 0.10, 0.15):
    eq = loans * (1 - loss) - liab
    print(f"si el mercado ve {loss:4.0%} de pérdida, patrimonio {eq:6.1f}"
          f" → P/B contable {eq / book_eq:4.2f}")

# al revés, infraestructura con P/B alto: libros a costo antiguo
print("\nSintético: costo en libros 100, valor actual 180, deuda 60")
book, now, debt = 100.0, 180.0, 60.0
print(f"patrimonio contable {book - debt:.0f}, a mercado {now - debt:.0f},"
      f" P/B a mercado {(now - debt) / (book - debt):.2f}")

# mismo P/B 0.6, razones distintas: libros tardíos o mercado errado
for why, eq_mkt in (("libros atrasados", 60.0), ("rebaja excesiva", 100.0)):
    print(f"P/B 0.60 · {why}: libros 100, valor real {eq_mkt:.0f}"
          f" → se paga {60.0 / eq_mkt:.2f}x el real")
