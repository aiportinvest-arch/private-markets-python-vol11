"""Chapter 22: read from the source what the 'What is private investing?'
screen is made of. Inputs: pages.js, pcommon.js, i18n/{ko,en,es}.json."""
import json, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch22/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
js = (ROOT / "app" / "pages.js").read_text(encoding="utf-8")
pc = (ROOT / "app" / "pcommon.js").read_text(encoding="utf-8")
L = {g: json.loads((ROOT / "i18n" / f"{g}.json").read_text("utf-8"))
     for g in ("ko", "en", "es")}
ko = L["en"]                       # the English strings

# 1) tools tab sidebar: MENUS.tools
tools = re.search(r"tools: (\{ calc: .*? \}) \};", pc).group(1)
menu = json.loads(re.sub(r"(\w+):", r'"\1":', tools))
print("1) Tools tab sidebar")
for g, pages in menu.items():
    print(f"  [{ko['menu.' + g]}] " + ", ".join(ko["page." + p] for p in pages))

# 2) read only the body of guide()
body = re.search(r"async function guide\(el\) \{(.*?)\n\}", js, re.S).group(1)
terms = json.loads(re.search(r"const terms = (\[.*?\]);", body).group(1))
steps = re.search(r"\[([\d, ]+)\]\.map\(i => `<li>\$\{t\(\"guide\.s\.",
                  body).group(1)
nstep = len(steps.split(","))
print(f"\n2) guide(): {nstep} steps, {len(terms)} terms, types from TYPE_SETS")
print("  Uses of data (D.):", body.count("D."), "/ href( calls:",
      body.count("href("), "/ ready:", re.findall(r"ready\((.*?)\)", body))
need = re.search(r'SET === "tools" \? (\[.*?\])', js).group(1)
print("  Data main() still loads on the tools tab:", need)

# 3) are the screen's string keys present in all three languages?
keys = (["page.guide", "guide.lead", "guide.c", "guide.dis"]
        + [f"guide.p{i}" for i in (1, 2, 3)]
        + [f"guide.s.{i}" for i in range(1, nstep + 1)]
        + [f"gl.{k}.{x}" for k in terms for x in ("t", "d")]
        + [f"ty.{k}" for k in json.loads(
            re.search(r"TYPE_SETS = (\[.*?\]);", pc).group(1))])
miss = {g: [k for k in keys if k not in d] for g, d in L.items()}
print(f"\n3) {len(keys)} string keys, missing:",
      {g: len(v) for g, v in miss.items()})
names = [ko[f"gl.{k}.t"] for k in terms]
print("  terms:", " · ".join(names[:6]))
print("       ", " · ".join(names[6:]))

# 4) are the four profiles on the site; where do the intro buttons go?
hits = [k for k, v in ko.items() if "investor profile" in v.lower()]
print(f"\n4) en.json: {len(ko):,} strings, 'investor profile' in {len(hits)}")
cta = re.findall(r'href\("(\w+)", "(\w+)"\)}">\$\{t\("(cover\.b\d)"\)', js)
for s, p, k in cta:
    print(f"  intro button '{ko[k]}' → {s}/{p}.html")
print("  Screen the tools tab icon opens:",
      re.search(r'st === "tools" \? "(\w+)"', pc).group(1))

