"""Capítulo 21: lee de pages.js las claves de texto que pide la pantalla tax
y revisa que estén en los tres archivos y si traen cifras."""
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch21/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
lines = (ROOT / "app/pages.js").read_text(encoding="utf-8").splitlines()
st = next(i for i, s in enumerate(lines) if s.startswith("async function tax("))
body = "\n".join(lines[st:st + 9])
items = re.findall(r'"(\w+)"', re.search(r"\[([^\]]*)\]\.map", body)[1])
print(f"función tax en la línea {st + 1}, {len(items)} puntos:")
print(" ", " ".join(items))

build = (ROOT / "build.py").read_text(encoding="utf-8")
sets = re.findall(r'"(\w+)"', re.search(r"TYPE_SETS = \[([^\]]*)\]", build)[1])
tools = re.search(r"TOOL_PAGES = \[([^\]]*)\]", build)[1]
print("Pestañas de tipo:", " ".join(sets), "/ tax en herramientas:", '"tax"' in tools)

keys = [f"tax.{k}.{c}" for k in items for c in "tda"]
keys += [f"tax.chk.{i}" for i in range(1, 6)]
keys += [f"tax.c.{s}" for s in sets]
keys += ["tax.t", "tax.what", "tax.ask", "tax.n", "tax.chk", "tax.link"]
print("Claves que pide la pantalla:", len(keys))

L = {}
for lang in ("ko", "en", "es"):
    L[lang] = json.loads((ROOT / f"i18n/{lang}.json").read_text(
        encoding="utf-8"))
    miss = [k for k in keys if k not in L[lang]]
    print(f"  {lang}: claves ausentes {len(miss)} {miss[:3]}")
print("  existe la clave vacía 'tax.c.':", "tax.c." in L["es"])

ko = L["es"]                       # desde aquí, textos en español
print("\nNombres de los puntos (primera columna de la tabla)")
for k in items:
    print(f"  {k:8} {ko[f'tax.{k}.t']}")

dig = [k for k in keys if re.search(r"\d", ko[k].replace("K-1", ""))]
print("\nTextos con cifras además de K-1:", dig or "ninguno")
n_d = sum(len(ko[f"tax.{k}.d"]) for k in items)
n_a = sum(len(ko[f"tax.{k}.a"]) for k in items)
print(f"Columna de descripción: media {n_d / len(items):.0f} car.; preguntas: "
      f"media {n_a / len(items):.0f}")
print("Preguntas que terminan en signo de interrogación:",
      sum(ko[f"tax.{k}.a"].endswith("?") for k in items), "/", len(items))
