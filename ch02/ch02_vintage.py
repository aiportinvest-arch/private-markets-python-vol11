"""2장: perf.json 의 빈티지 묶음별 중앙값으로 '늦게 만든 펀드일수록 돌려받은 돈이 적다'를
확인한다. 연기금 공개 표에서 계산한 파생 통계(분위수)만 쓴다. 펀드별 값은 없다."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch02/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
P = json.loads((ROOT / "data" / "perf.json").read_text(encoding="utf-8"))
print("기준일", P["asof"], " 최소 표본", P["min_n"])


def med(b, m):
    return None if b[m] is None else b[m][1]          # [p25, p50, p75] 의 가운데


def f(v, d=2):
    return "  빈칸" if v is None else f"{v:6.{d}f}"


for src in ("calpers", "calstrs"):
    st = P["src"][src]["cls"]["buyout"]
    print(f"\n{src} / buyout (전체 {st['n']}개)")
    print("  빈티지       n    DPI   TVPI  TVPI-DPI")
    for b in st["by_vintage"]:
        dpi, tv = med(b, "dpi"), med(b, "tvpi")
        gap = None if dpi is None or tv is None else tv - dpi
        print(f"  {b['b']:9s} {b['n']:4d} {f(dpi)} {f(tv)} {f(gap)}")

# 2020년 이전 빈티지만(mature) 과 전체의 DPI 중앙값 비교
print("\n전체 vs 2020년 이전(mature) DPI 중앙값")
for src in ("calpers", "calstrs"):
    st = P["src"][src]["cls"]["buyout"]
    a, m = st["dpi"], st["mature"]["dpi"]
    print(f"  {src:8s} 전체 n={st['n']:3d} DPI {a[1]:.3f}"
          f" | mature n={st['mature']['n']:3d} DPI {m[1]:.3f}")
