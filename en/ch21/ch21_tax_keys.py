"""Chapter 21: read the string keys the tax screen calls from pages.js and
check that all three string files have them, and look for digits."""
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch21/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
lines = (ROOT / "app/pages.js").read_text(encoding="utf-8").splitlines()
st = next(i for i, s in enumerate(lines) if s.startswith("async function tax("))
body = "\n".join(lines[st:st + 9])
items = re.findall(r'"(\w+)"', re.search(r"\[([^\]]*)\]\.map", body)[1])
print(f"tax function at line {st + 1}, {len(items)} items:")
print(" ", " ".join(items))

build = (ROOT / "build.py").read_text(encoding="utf-8")
sets = re.findall(r'"(\w+)"', re.search(r"TYPE_SETS = \[([^\]]*)\]", build)[1])
tools = re.search(r"TOOL_PAGES = \[([^\]]*)\]", build)[1]
print("Type tabs:", " ".join(sets), "/ tax in tool tabs:", '"tax"' in tools)

keys = [f"tax.{k}.{c}" for k in items for c in "tda"]
keys += [f"tax.chk.{i}" for i in range(1, 6)]
keys += [f"tax.c.{s}" for s in sets]
keys += ["tax.t", "tax.what", "tax.ask", "tax.n", "tax.chk", "tax.link"]
print("Keys the screen calls:", len(keys))

L = {}
for lang in ("ko", "en", "es"):
    L[lang] = json.loads((ROOT / f"i18n/{lang}.json").read_text(
        encoding="utf-8"))
    miss = [k for k in keys if k not in L[lang]]
    print(f"  {lang}: missing keys {len(miss)} {miss[:3]}")
print("  blank-tab key 'tax.c.' exists:", "tax.c." in L["en"])

ko = L["en"]                       # English strings from here on
print("\nItem names (first column of the screen table)")
for k in items:
    print(f"  {k:8} {ko[f'tax.{k}.t']}")

dig = [k for k in keys if re.search(r"\d", ko[k].replace("K-1", ""))]
print("\nStrings with digits other than K-1:", dig or "none")
n_d = sum(len(ko[f"tax.{k}.d"]) for k in items)
n_a = sum(len(ko[f"tax.{k}.a"]) for k in items)
print(f"Description column avg {n_d / len(items):.0f} chars, question "
      f"column avg {n_a / len(items):.0f}")
print("Question column ends with a question mark:",
      sum(ko[f"tax.{k}.a"].endswith("?") for k in items), "/", len(items))
