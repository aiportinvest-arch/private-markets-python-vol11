"""23장: 출처·기준일 표(sources.json)의 날짜를 각 자료 파일이 스스로 적은 날짜와 대조하고,
기준일이 자료에서 오지 않고 코드에 적혀 있는 곳을 찾는다.
입력: AIPORT_ROOT/data/*.json, pipeline/*.py."""
import json, os, re, sys
from datetime import date
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch23/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = {p.stem: json.loads(p.read_text("utf-8"))
     for p in (ROOT / "data").glob("*.json")}
MON = {m: i for i, m in enumerate(
    "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), 1)}
QEND = {"1": "03-31", "2": "06-30", "3": "09-30", "4": "12-31"}


def norm(s):                       # 네 가지 표기를 날짜 하나로
    s = str(s)
    if re.fullmatch(r"\d{4}-\d\d-\d\d", s):
        return date.fromisoformat(s)
    if re.fullmatch(r"\d{8}", s):
        return date(int(s[:4]), int(s[4:6]), int(s[6:]))
    if m := re.fullmatch(r"(\d{4})Q([1-4])", s):
        return date.fromisoformat(f"{m[1]}-{QEND[m[2]]}")
    if m := re.fullmatch(r"(\d\d)-([A-Z]{3})-(\d{4})", s):
        return date(int(m[3]), MON[m[2]], int(m[1]))
    return None                    # '2025' 처럼 연도만 있으면 날짜로 못 바꾼다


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
print(f"1) sources.json built = {built}, 출처 {len(S['sources'])}개")
print("  출처      표의 날짜       파일의 날짜     같은가  built 까지 날 수")
for s in sorted(S["sources"], key=lambda s: norm(s["asof"]) or date.min):
    a, f = norm(s["asof"]), FILE[s["id"]]
    same = "연도만" if a is None else "예" if a == norm(f) else "아니요"
    age = f"{(built - a).days:>5d}" if a else "    —"
    print(f"  {s['id']:8s} {str(s['asof']):13s} {str(f):13s} {same:4s} {age}"
          f"  ({s['cad']})")

print("\n2) 출처 표에 없는 날짜")
print(f"  kr.vt.asof(벤처투자조합 등록) = {kr['vt']['asof']}"
      f"  ← kvic 줄은 fof.asof {kr['fof']['asof']} 를 쓴다")
for k in ("maturity", "pik", "series"):
    print(f"  {k}.json asof = {J[k]['asof']}")
print("  extra.json 에는 asof 가 없다. 금리 마지막 분기 =", ex["quarters"][-1])

print("\n3) 파이프라인에서 asof 가 자료가 아닌 값으로 정해지는 곳")
pat = re.compile(r'"asof": ?("[\d-]+"|BUILT|dt\.date\.today\(\)'
                 r'\.isoformat\(\)|tools\["sp500"\]\["asof"\])')
for p in sorted((ROOT / "pipeline").glob("*.py")):
    for n, line in enumerate(p.read_text("utf-8").splitlines(), 1):
        for m in pat.finditer(line):
            ids = re.findall(r'"id": "(\w+)"', line)
            where = f" (출처 {ids[0]})" if ids else ""
            print(f"  pipeline/{p.name}:{n}  asof = {m[1]}{where}")
        if '"asof": {' in line:            # perf.json: 두 연기금 날짜를 손으로
            for m in re.finditer(r'"(\w+)": "([\d-]+)"', line):
                print(f"  pipeline/{p.name}:{n}  asof.{m[1]} = \"{m[2]}\"")
