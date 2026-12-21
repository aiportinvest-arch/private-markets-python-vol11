"""3장: sources.json 의 출처 16종을 탭별로 세고, 기준일 글자를 날짜로 맞춰 간격을 잰다.
출처 표의 기준일과 각 자료 파일이 스스로 적은 기준일이 같은지도 대조한다."""
import datetime as dt
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch03/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def load(name):
    f = ROOT / "data" / f"{name}.json"
    return json.loads(f.read_text(encoding="utf-8"))


def to_date(s):                     # 출처 표에 섞여 있는 네 가지 꼴
    s = s.strip()
    if len(s) == 6 and s[4] == "Q":                      # 2025Q4
        y, m = int(s[:4]), int(s[5]) * 3                  # 분기 마지막 달
        nxt = dt.date(y + m // 12, m % 12 + 1, 1)
        return nxt - dt.timedelta(days=1)                # 분기 마지막 날
    for fmt in ("%Y-%m-%d", "%d-%b-%Y", "%Y%m%d"):       # 31-DEC-2025, 20261031
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    if len(s) == 4:                                      # 2025
        return dt.date(int(s), 12, 31)
    raise ValueError(s)


S = load("sources")
print("출처", len(S["sources"]), "종, 만든 날", S["built"])
TABS = ["pe", "vc", "hf", "credit", "real", "sec", "tools"]
print("\n탭   출처수  가장 이른 기준일 ~ 가장 늦은 기준일   간격")
for tab in TABS:
    rows = [s for s in S["sources"] if tab in s["sets"]]
    ds = sorted((to_date(s["asof"]), s["id"]) for s in rows)
    gap = (ds[-1][0] - ds[0][0]).days
    print(f"{tab:6s} {len(rows):4d}   {ds[0][0]} ({ds[0][1]:7s}) ~"
          f" {ds[-1][0]} ({ds[-1][1]:6s}) {gap:4d}일")
six = [s["id"] for s in S["sources"] if all(t in s["sets"] for t in TABS[:6])]
print("여섯 유형 탭 모두에 쓰이는 출처:", six)

pf, kr = load("pf"), load("kr")
a, b = to_date(pf["asof"]), dt.date.fromisoformat(kr["nav"]["asof"])
print(f"\n사모주식 개관 결론 두 줄: {pf['asof']}({a}) 와 {b} 사이 {(b - a).days}일")

own = {"formpf": pf["asof"], "formd": load("formd")["asof"],
       "secfin": load("mgr")["asof"], "fscnav": kr["nav"]["asof"],
       "kofia": kr["report"]["asof"], "kvic": kr["fof"]["asof"],
       "kvic(vt)": kr["vt"]["asof"], "mkt": load("market")["asof"],
       "opt": load("options")["asof"], "dart": load("dart")["asof"],
       "idx": load("tools")["sp500"]["asof"]}
print("\n출처 표 기준일 vs 자료 파일이 스스로 적은 기준일")
tab = {s["id"]: s["asof"] for s in S["sources"]}
for k, v in own.items():
    t = tab[k.split("(")[0]]
    mark = "같음" if to_date(t) == to_date(v) else "다름"
    print(f"  {k:9s} 출처표 {t:12s} 파일 {v:12s} {mark}")
rq = load("extra")["rates"]["quarters"][-1]
print(f"  rate      출처표 {tab['rate']:12s} 금리 파일(extra)은 날짜 없이"
      f" 마지막 분기 {rq}")
