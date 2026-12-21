"""19장: options.json 과 maturity.json 을 읽어 options·term 화면이
보여 줄 값을 탭별로 요약하고, 빈 값이 숨은 곳을 찾는다."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch19/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
DATA = Path(os.environ["AIPORT_ROOT"]) / "data"
M = json.loads((DATA / "market.json").read_text(encoding="utf-8"))
OP = json.loads((DATA / "options.json").read_text(encoding="utf-8"))
MA = json.loads((DATA / "maturity.json").read_text(encoding="utf-8"))
O = OP["u"]
print("옵션 기준일", OP["asof"], "· 기초자산", len(O), "개")

print("\n탭      대상  iv30 최고       iv30 범위    쏠림  만기값  오름")
for tab, u in M["uni"].items():
    names = [k for k in u["tk"] + [u["etf"]] if k in O]   # 화면 순서
    top = max(names, key=lambda k: O[k]["iv30"])
    ivs = [O[k]["iv30"] for k in names]
    sk = sum(O[k]["skew"] is not None for k in names)
    nt = [k for k in names if O[k]["terms"]]
    up = sum(O[k]["terms"][-1][2] > O[k]["terms"][0][2] for k in nt)
    print(f"{tab:6} {len(names):4}  {top:6}{O[top]['iv30']:5.1f}%  "
          f"{min(ivs):5.1f}~{max(ivs):5.1f}%  {sk:3}  {len(nt):4}  {up:3}")

zero = [k for k, o in O.items() if not o["iv30"]]
noterm = [k for k in M["uni"]["credit"]["tk"] + ["BIZD"] if not O[k]["terms"]]
print("\niv30 = 0:", ", ".join(zero))
print(f"사모대출 탭 목록에서 만기별 값 없음 {len(noterm)}개:")
print("  " + ", ".join(noterm))

o = O["ARCC"]
print(f"\nARCC iv30 {o['iv30']:.1f}%, 만기별 등가격(만기까지 날수: 값)")
cells = [f"{d}일: {iv:.2f}%" for _, d, iv in o["terms"]]
print("  " + ", ".join(cells[:3]))
print("  " + ", ".join(cells[3:]))
gaps = [b[1] - a[1] for a, b in zip(o["terms"], o["terms"][1:])]
print("  만기 사이 간격(일):", gaps)

top = MA["years"][MA["n"].index(max(MA["n"]))]
print(f"\n벤처조합 만기: 전체 {MA['total']:,}개, 막대 합 {sum(MA['n']):,}개")
print(f"  가장 몰린 해 {top}년 ({max(MA['n'])}개)")
