"""Chapter 23: compare the dates in the sources table (sources.json) with the
dates each data file states, and find where an as-of date is set in code.
Inputs: AIPORT_ROOT/data/*.json, pipeline/*.py."""
import json, os, re, sys
from datetime import date
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output in ch23/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = {p.stem: json.loads(p.read_text("utf-8"))
     for p in (ROOT / "data").glob("*.json")}
MON = {m: i for i, m in enumerate(
    "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), 1)}
QEND = {"1": "03-31", "2": "06-30", "3": "09-30", "4": "12-31"}


def norm(s):                       # four notations into one date
    s = str(s)
    if re.fullmatch(r"\d{4}-\d\d-\d\d", s):
        return date.fromisoformat(s)
    if re.fullmatch(r"\d{8}", s):
        return date(int(s[:4]), int(s[4:6]), int(s[6:]))
    if m := re.fullmatch(r"(\d{4})Q([1-4])", s):
        return date.fromisoformat(f"{m[1]}-{QEND[m[2]]}")
    if m := re.fullmatch(r"(\d\d)-([A-Z]{3})-(\d{4})", s):
        return date(int(m[3]), MON[m[2]], int(m[1]))
    return None                    # a year alone like '2025' has no date


kr, ex = J["kr"], J["extra"]["rates"]
FILE = {"formpf": J["pf"]["asof"], "formd": J["formd"]["asof"],
        "f13": max(x["d"] for x in J["mgr"]["f13"]), "secfin": J["mgr"]["asof"],
        "calpers": J["perf"]["asof"]["calpers"],
        "calstrs": J["perf"]["asof"]["calstrs"],
        "fscnav": kr["nav"]["asof"], "kofia": kr["report"]["asof"],
        "kvic": kr["fof"]["asof"], "vcs": kr["vc_industry"]["asof"],
        "dart": J["dart"]["asof"], "rate": ex["quarters"][-1],
        "idx": J["tools"]["sp500"]["asof"], "mkt": J["market"]["asof"],
        "opt": J["options"]["asof"], "ecos": ex["quarters"][-1]}
S = J["sources"]
built = date.fromisoformat(S["built"])
print(f"1) sources.json built = {built}, {len(S['sources'])} sources")
print("  source    date in table   date in file    same?   days to built")
for s in sorted(S["sources"], key=lambda s: norm(s["asof"]) or date.min):
    a, f = norm(s["asof"]), FILE[s["id"]]
    same = "yr only" if a is None else "yes" if a == norm(f) else "no"
    age = f"{(built - a).days:>5d}" if a else "    —"
    print(f"  {s['id']:8s} {str(s['asof']):13s} {str(f):13s} {same:4s} {age}"
          f"  ({s['cad']})")

print("\n2) Dates that are not in the sources table")
print(f"  kr.vt.asof (venture partnership registry) = {kr['vt']['asof']}"
      f"  ← the kvic row uses fof.asof {kr['fof']['asof']}")
for k in ("maturity", "pik", "series"):
    print(f"  {k}.json asof = {J[k]['asof']}")
print("  extra.json has no asof. Last rate quarter =", ex["quarters"][-1])

print("\n3) Where the pipeline sets asof to something other than the data")
pat = re.compile(r'"asof": ?("[\d-]+"|BUILT|dt\.date\.today\(\)'
                 r'\.isoformat\(\)|tools\["sp500"\]\["asof"\])')
for p in sorted((ROOT / "pipeline").glob("*.py")):
    for n, line in enumerate(p.read_text("utf-8").splitlines(), 1):
        for m in pat.finditer(line):
            ids = re.findall(r'"id": "(\w+)"', line)
            where = f" (source {ids[0]})" if ids else ""
            print(f"  pipeline/{p.name}:{n}  asof = {m[1]}{where}")
        if '"asof": {' in line:            # perf.json: two pension dates by hand
            for m in re.finditer(r'"(\w+)": "([\d-]+)"', line):
                print(f"  pipeline/{p.name}:{n}  asof.{m[1]} = \"{m[2]}\"")
