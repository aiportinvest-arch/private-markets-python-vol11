"""3장: build_data.py 의 빈칸 규칙(MINN = 5, q3)을 다시 적용하고,
perf.json 의 빈티지 칸 72개 가운데 몇 칸이 비었는지, 왜 비었는지 센다."""
import json
import os
import sys
from pathlib import Path

MINN = 5


def pct(a, p):                                   # build_data.py:29-31 과 같은 식
    a = sorted(a)
    k = (len(a) - 1) * p
    f = int(k)
    c = min(f + 1, len(a) - 1)
    return a[f] + (a[c] - a[f]) * (k - f)


def q3(a):                                       # build_data.py:32-33
    if len(a) < MINN:
        return None
    return [round(pct(a, .25), 3), round(pct(a, .5), 3), round(pct(a, .75), 3)]


print("q3([3, 8, 12, 15, 30]) =", q3([3, 8, 12, 15, 30]))
print("q3([3, 8, 12, 15])     =", q3([3, 8, 12, 15]))
print("q3([1, 2, 3, 4, 100])  =", q3([1, 2, 3, 4, 100]), "<- 큰 값 하나는 p75 밖")

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch03/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
P = json.loads((ROOT / "data" / "perf.json").read_text(encoding="utf-8"))
CLS = ["buyout", "growth", "vc", "credit", "real", "sec"]
cells = [(s, c, b) for s in ("calpers", "calstrs") for c in CLS
         for b in P["src"][s]["cls"][c]["by_vintage"]]
print(f"\n빈티지 칸 {len(cells)}개 = 자료 2 x 분류 {len(CLS)} x 묶음"
      f" {len(P['buckets'])}")
for m in ("irr", "tvpi", "dpi"):
    blank = [x for x in cells if x[2][m] is None]
    small = sum(1 for x in blank if x[2]["n"] < MINN)
    print(f"  {m:4s}: 빈칸 {len(blank):2d} ({len(blank) / len(cells):.1%})"
          f" = 펀드 5개 미만 {small} + 5개 이상인데 빈칸 {len(blank) - small}")

print("\n펀드가 5개 이상인데 빈칸인 칸(지표별)")
for s, c, b in cells:
    miss = [m for m in ("irr", "tvpi", "dpi") if b[m] is None]
    if b["n"] >= MINN and miss:
        print(f"  {s:8s} {c:7s} {b['b']:8s} n={b['n']:3d}  빈 지표 {miss}")

print("\n분류별 칸 수(빈티지 6묶음 x 2자료 = 12칸 중 TVPI 빈칸)")
for c in CLS:
    k = sum(1 for s, cc, b in cells if cc == c and b["tvpi"] is None)
    tot = sum(P["src"][s]["cls"][c]["n"] for s in ("calpers", "calstrs"))
    print(f"  {c:7s} 빈칸 {k:2d}/12  펀드 {tot:3d}개")
