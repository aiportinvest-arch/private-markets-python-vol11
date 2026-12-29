"""Capítulo 23: recuenta las tablas de vacíos de las seis pestañas con los
archivos de texto de la pantalla (i18n/*.json) y coteja con pages.js si las
filas comunes siguen vigentes. Entradas: app/, i18n/{ko,en,es}.json."""
import json, os, re, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch23/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
js = (ROOT / "app" / "pages.js").read_text(encoding="utf-8")
pc = (ROOT / "app" / "pcommon.js").read_text(encoding="utf-8")
L = {g: json.loads((ROOT / "i18n" / f"{g}.json").read_text("utf-8"))
     for g in ("ko", "en", "es")}
ko = L["es"]                       # textos en español
GAPN = int(re.search(r"const GAPN = (\d+);", js).group(1))
SETS = json.loads(re.search(r"TYPE_SETS = (\[.*?\]);", pc).group(1))
ST = ["blank", "proxy", "derived", "none"]


def rows(s):                       # las 8 filas en el orden de gaps()
    own = [f"gap.{s}.{i}" for i in range(1, GAPN + 1)]
    return own + [f"gap.all.{i}" for i in (1, 2, 3)]


print(f"1) GAPN = {GAPN}, {len(SETS)} pestañas → {GAPN} + 3 filas comunes")
tot, own_tot = Counter(), Counter()
print("  pestaña " + "".join(f"{ko['gst.' + s]:>17s}" for s in ST) + "  total")
for s in SETS:
    c = Counter(ko[k + ".s"] for k in rows(s))
    tot += c
    own_tot += Counter(ko[k + ".s"] for k in rows(s)[:GAPN])
    print(f"  {s:7s} " + "".join(f"{c[x]:>17d}" for x in ST)
          + f"  {sum(c.values()):>5d}")
print("  total   " + "".join(f"{tot[x]:>17d}" for x in ST)
      + f"  {sum(tot.values()):>5d}")
print("  Filas propias, sin las 3 comunes:", dict(own_tot), "=", sum(own_tot.values()))

extra = [k for k in ko if re.fullmatch(rf"gap\.\w+\.{GAPN + 1}\.i", k)]
print(f"  Pestañas con clave de fila {GAPN + 1}: {extra or 'ninguna'} (GAPN ok)")

# 2) ¿mismo estado en los tres? (la pantalla lo retraduce con gst.)
diff = [k for s in SETS for k in rows(s)
        if len({L[g][k + '.s'] for g in L}) > 1]
print("\n2) Filas con estado distinto según el idioma:", diff or "ninguna")

# 3) texto de las filas comunes frente a las pantallas actuales
print("\n3) Filas comunes")
for i in (1, 2, 3):
    k = f"gap.all.{i}"
    print(f"  {i}. {ko[k + '.i']} [{ko['gst.' + ko[k + '.s']]}]"
          f" {ko[k + '.w'][:40]}…")
merge = re.search(r"export const MERGE = (\{.*?\});", pc).group(1)
merge = json.loads(re.sub(r"(\w+):", r'"\1":', merge))
hub = [n for n, a in merge.items() if "fxhedge" in a]
print("  Pantalla agrupada con la vista fxhedge:", hub,
      "/ función definida:", "async function fxhedge(" in js)
print(f"  vista: '{ko['page.fxhedge']}', pantalla: '{ko['page.ratehub']}'")
tools = re.search(r"tools: \{ (calc: .*?) \}", pc).group(1)
print("  Pantallas de herramientas:", re.findall(r'"(\w+)"', tools))

# 4) agrupa los motivos por palabras (primera pasada, revisar a mano)
KEY = [("pago/miembros", ("de pago", "para miembros")),
       ("sin recopilar", ("conjunto recopilado", "esta recopilación",
                   "no se recopil", "no se estructur", "se rompieron", "no se encontr")),
       ("muestra/unidad", ("unidad", "actualmente registradas", "unos diez", "pocos fondos", "de 4 a 8")),
       ("sin categoría", ("no hay", "no tiene",
                   "ni el", "no contienen"))]
print("\n4) Palabras del motivo en las 30 filas propias (primer grupo)")
grp = {}
for s in SETS:
    for i, k in enumerate(rows(s)[:GAPN], 1):
        w = ko[k + ".w"].lower()
        g = "no se construye" if ko[k + ".s"] == "none" else next(
            (n for n, ws in KEY if any(x in w for x in ws)), "otro")
        grp.setdefault(g, []).append(f"{s}{i}")
for g, ks in grp.items():
    print(f"  {g:15s} {len(ks):>2d} filas: {' '.join(ks)}")
