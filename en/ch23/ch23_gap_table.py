"""Chapter 23: recount the blank-cell tables of the six tabs from the string
files the screen uses (i18n/*.json), and check against pages.js that the
shared rows still match the screens. Inputs: app/, i18n/{ko,en,es}.json."""
import json, os, re, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch23/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
js = (ROOT / "app" / "pages.js").read_text(encoding="utf-8")
pc = (ROOT / "app" / "pcommon.js").read_text(encoding="utf-8")
L = {g: json.loads((ROOT / "i18n" / f"{g}.json").read_text("utf-8"))
     for g in ("ko", "en", "es")}
ko = L["en"]                       # the English strings
GAPN = int(re.search(r"const GAPN = (\d+);", js).group(1))
SETS = json.loads(re.search(r"TYPE_SETS = (\[.*?\]);", pc).group(1))
ST = ["blank", "proxy", "derived", "none"]


def rows(s):                       # build 8 rows in the order of gaps()
    own = [f"gap.{s}.{i}" for i in range(1, GAPN + 1)]
    return own + [f"gap.all.{i}" for i in (1, 2, 3)]


print(f"1) GAPN = {GAPN}, {len(SETS)} tabs → {GAPN} + 3 shared rows each")
tot, own_tot = Counter(), Counter()
print("  tab     " + "".join(f"{ko['gst.' + s]:>17s}" for s in ST) + "  total")
for s in SETS:
    c = Counter(ko[k + ".s"] for k in rows(s))
    tot += c
    own_tot += Counter(ko[k + ".s"] for k in rows(s)[:GAPN])
    print(f"  {s:7s} " + "".join(f"{c[x]:>17d}" for x in ST)
          + f"  {sum(c.values()):>5d}")
print("  total   " + "".join(f"{tot[x]:>17d}" for x in ST)
      + f"  {sum(tot.values()):>5d}")
print("  Type rows without the 3 shared:", dict(own_tot), "=", sum(own_tot.values()))

extra = [k for k in ko if re.fullmatch(rf"gap\.\w+\.{GAPN + 1}\.i", k)]
print(f"  Tabs with a key for row {GAPN + 1}: {extra or 'none'} (GAPN fits)")

# 2) same status value in all three? (the screen translates it again via gst.)
diff = [k for s in SETS for k in rows(s)
        if len({L[g][k + '.s'] for g in L}) > 1]
print("\n2) Rows whose status differs by language:", diff or "none")

# 3) shared-row wording against the screens that exist now
print("\n3) Shared rows")
for i in (1, 2, 3):
    k = f"gap.all.{i}"
    print(f"  {i}. {ko[k + '.i']} [{ko['gst.' + ko[k + '.s']]}]"
          f" {ko[k + '.w'][:40]}…")
merge = re.search(r"export const MERGE = (\{.*?\});", pc).group(1)
merge = json.loads(re.sub(r"(\w+):", r'"\1":', merge))
hub = [n for n, a in merge.items() if "fxhedge" in a]
print("  Grouped screen holding the fxhedge view:", hub,
      "/ function defined:", "async function fxhedge(" in js)
print(f"  view: '{ko['page.fxhedge']}', grouped screen: '{ko['page.ratehub']}'")
tools = re.search(r"tools: \{ (calc: .*?) \}", pc).group(1)
print("  Tools tab screens:", re.findall(r'"(\w+)"', tools))

# 4) group the reason cells by wording (first pass, to re-check by hand)
KEY = [("paid/member", ("paid", "member-only")),
       ("not collected", ("collected set", "this collection", "was collected",
                   "were not", "broke", "not found")),
       ("sample/unit", ("no unit", "registered ones", "only about", "few pension", "4 to 8")),
       ("no category", ("no ",
                   "neither"))]
print("\n4) Reason wording of the 30 type rows (first matching group)")
grp = {}
for s in SETS:
    for i, k in enumerate(rows(s)[:GAPN], 1):
        w = ko[k + ".w"].lower()
        g = "not built" if ko[k + ".s"] == "none" else next(
            (n for n, ws in KEY if any(x in w for x in ws)), "other")
        grp.setdefault(g, []).append(f"{s}{i}")
for g, ks in grp.items():
    print(f"  {g:13s} {len(ks):>2d} rows: {' '.join(ks)}")
