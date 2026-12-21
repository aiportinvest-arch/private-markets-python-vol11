"""23장: 빈칸 현황표가 문구로 적은 사유를 자료 파일의 숫자로 확인한다.
(1) 성과 분포의 빈칸 칸 수와 그 원인, (2) 사유 문구 속 표본 크기, (3) 없는 시계열·없는 유형,
(4) 살아남은 조합만 남은 등록연도별 수.  입력: AIPORT_ROOT/data/*.json."""
import json, os, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch23/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda n: json.loads((ROOT / "data" / f"{n}.json").read_text("utf-8"))
perf, tools, pf, kr = J("perf"), J("tools"), J("pf"), J("kr")
CLS = ["buyout", "growth", "vc", "credit", "real", "sec"]
MIN = perf["min_n"]

print(f"1) 성과 분포 칸: 연기금 2 × 유형 {len(CLS)} × 빈티지 구간"
      f" {len(perf['buckets'])} = {2 * len(CLS) * len(perf['buckets'])}칸")
print(f"  분위수를 내는 표본 기준 {MIN}개(pipeline/build_data.py 의 MINN)")
why = Counter()
blank = {k: 0 for k in ("irr", "tvpi", "dpi")}
for s, d in perf["src"].items():
    for c in CLS:
        for b in d["cls"][c]["by_vintage"]:
            for k in blank:
                blank[k] += b[k] is None
            if b["irr"] is None:
                why["펀드 수 < 5" if b["n"] < MIN else "펀드는 있으나 IRR 값이 적음"] += 1
                if b["n"] >= MIN:
                    print(f"  {s} {c} {b['b']}: n={b['n']}, IRR 빈칸,"
                          f" TVPI {b['tvpi']}")
al = perf["src"]["calpers"]["cls"]["all"]["by_vintage"][-1]
print(f"  (참고) calpers 프로그램 전체 {al['b']}: n={al['n']}, IRR {al['irr']}")
print("  빈칸 칸 수:", blank)
print("  IRR 빈칸의 원인:", dict(why))
for s, d in perf["src"].items():
    full = [c for c in CLS if all(b["irr"] for b in d["cls"][c]["by_vintage"])]
    none = [c for c in CLS
            if not any(b["irr"] for b in d["cls"][c]["by_vintage"])]
    print(f"  {s}: 여섯 구간이 다 찬 유형 {full or '없음'},"
          f" 한 칸도 없는 유형 {none}")

print("\n2) 사유 문구의 표본 크기를 자료에서 확인")
for c, said in (("sec", "각 표 4~8개"), ("real", "각 표 10여 개")):
    n = {s: d["cls"][c]["n"] for s, d in perf["src"].items()}
    print(f"  {c}: 문구 '{said}' / 자료 {n}")
for s, d in perf["src"].items():
    nb = d["cls"]["buyout"]["n"]
    print(f"  {s}: 전체 {d['n_total']}개 중 바이아웃 {nb}개"
          f" ({nb / d['n_total']:.0%})")

print("\n3) 없는 것")
print("  tools.json 의 지수:", list(tools), "→ KOSPI 시계열 없음")
sp = tools["sp500"]
print(f"  S&P 500 환산지수 {sp['dates'][0]} ~ {sp['dates'][-1]}"
      f" ({len(sp['dates'])}개 분기)")
print("  → 첫 분기말보다 앞선 현금흐름은 PME 를 계산하지 못한다")
print("  Form PF 유형 키:", list(pf["types"]))
print("  → 사모대출 전용 키 없음(abs 로 대신)")
print(f"  Form PF 분기 {pf['quarters'][0]} ~ {pf['quarters'][-1]}")

print("\n4) 국내 벤처투자조합: 지금 등록된 조합만 센 등록연도별 수")
vt = kr["vt"]
print(f"  asof {vt['asof']}, 조합 {vt['n']:,}개, 목적 Secondary {vt['sec_total']}개"
      f" {vt['sec_amt_total']}조원")
pairs = [f"{y}:{n}" for y, n in zip(vt["years"], vt["count"])]
for i in range(0, len(pairs), 8):
    print("    " + "  ".join(pairs[i:i + 8]))
old = sum(n for y, n in zip(vt["years"], vt["count"]) if int(y) <= 2013)
print(f"  2013년 이전 등록으로 남은 조합 {old}개"
      f" ({old / vt['n']:.1%}): 청산된 옛 조합은 자료에 없다")
