"""Capítulo 22: lee del código de qué está hecha la pantalla
'¿Qué es la inversión privada?'. Entradas: pages.js, pcommon.js, i18n."""
import json, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea la salida guardada en ch22/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
js = (ROOT / "app" / "pages.js").read_text(encoding="utf-8")
pc = (ROOT / "app" / "pcommon.js").read_text(encoding="utf-8")
L = {g: json.loads((ROOT / "i18n" / f"{g}.json").read_text("utf-8"))
     for g in ("ko", "en", "es")}
ko = L["es"]                       # textos en español

# 1) barra lateral de herramientas: MENUS.tools
tools = re.search(r"tools: (\{ calc: .*? \}) \};", pc).group(1)
menu = json.loads(re.sub(r"(\w+):", r'"\1":', tools))
print("1) Barra lateral de la pestaña de herramientas")
for g, pages in menu.items():
    print(f"  [{ko['menu.' + g]}] " + ", ".join(ko["page." + p] for p in pages))

# 2) lee solo el cuerpo de guide()
body = re.search(r"async function guide\(el\) \{(.*?)\n\}", js, re.S).group(1)
terms = json.loads(re.search(r"const terms = (\[.*?\]);", body).group(1))
steps = re.search(r"\[([\d, ]+)\]\.map\(i => `<li>\$\{t\(\"guide\.s\.",
                  body).group(1)
nstep = len(steps.split(","))
print(f"\n2) guide(): {nstep} pasos, {len(terms)} términos, tipos: TYPE_SETS")
print("  Usos de datos (D.):", body.count("D."), "/ llamadas href(:",
      body.count("href("), "/ ready:", re.findall(r"ready\((.*?)\)", body))
need = re.search(r'SET === "tools" \? (\[.*?\])', js).group(1)
print("  Datos que main() carga igual en herramientas:", need)

# 3) ¿están las claves de la pantalla en los tres idiomas?
keys = (["page.guide", "guide.lead", "guide.c", "guide.dis"]
        + [f"guide.p{i}" for i in (1, 2, 3)]
        + [f"guide.s.{i}" for i in range(1, nstep + 1)]
        + [f"gl.{k}.{x}" for k in terms for x in ("t", "d")]
        + [f"ty.{k}" for k in json.loads(
            re.search(r"TYPE_SETS = (\[.*?\]);", pc).group(1))])
miss = {g: [k for k in keys if k not in d] for g, d in L.items()}
print(f"\n3) {len(keys)} claves de texto, ausentes:",
      {g: len(v) for g, v in miss.items()})
names = [ko[f"gl.{k}.t"] for k in terms]
print("  términos:", " · ".join(names[:6]))
print("       ", " · ".join(names[6:]))

# 4) ¿están los perfiles en el sitio? ¿adónde llevan los botones?
hits = [k for k, v in ko.items() if "perfil del inversi" in v.lower()]
print(f"\n4) es.json: {len(ko):,} textos, 'perfil del inversionista' en {len(hits)}")
cta = re.findall(r'href\("(\w+)", "(\w+)"\)}">\$\{t\("(cover\.b\d)"\)', js)
for s, p, k in cta:
    print(f"  botón de inicio '{ko[k]}' → {s}/{p}.html")
print("  Pantalla que abre el icono de herramientas:",
      re.search(r'st === "tools" \? "(\w+)"', pc).group(1))

