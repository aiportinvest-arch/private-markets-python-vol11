# ch08_site.py — 7장에 이어 벤처 탭(8장)의 숫자를 사이트 자료에서 다시 꺼낸다.
# formd.json·perf.json·kr.json·maturity.json 을 읽고,
# 단계 비중(stage_share)이 해마다 100%로 닫히는지 확인한다.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch08/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
fd, perf = J("formd.json"), J("perf.json")
kr, mat = J("kr.json"), J("maturity.json")

# 1) Form D 최근 4개 분기: 건수와 평균 판매액(판매액 합 ÷ 최초 신고 건수)
avg = {}
for k in ("vc", "pe", "hf"):
    c = fd["cls"][k]; n4, s4 = sum(c["n"][-4:]), sum(c["sold"][-4:])
    avg[k] = s4 / n4 * 1000
    print(f"[Form D {fd['quarters'][-4]}~{fd['asof']}] {k}: {n4:,}건, "
          f"합 {s4:.1f}B, 평균 {avg[k]:.2f}M달러")
print(f"  사모주식 ÷ 벤처 평균 판매액 = {avg['pe'] / avg['vc']:.1f}배")

# 2) 연기금 벤처: 표본 수 n 과 IRR 이 있는 펀드 수 n_irr, 빈티지 묶음
for s in ("calpers", "calstrs"):
    st = perf["src"][s]["cls"]["vc"]; mt = st["mature"]
    print(f"[{s} vc] n={st['n']} n_irr={st['n_irr']} IRR={st['irr']}")
    print(f"   DPI={st['dpi']}")
    print(f"   성숙 n={mt['n']} IRR={mt['irr']}")
    print(f"   성숙 DPI={mt['dpi']}")
    print("   빈티지 묶음 n:", " ".join(f"{b['b']}:{b['n']}"
                                   for b in st["by_vintage"]))

# 3) 단계 비중: 해마다 합계, 초기 비중의 첫 해→마지막 해
S = kr["stage_share"]; Y = S["years"]
sums = [round(a + b + c, 1) for a, b, c in zip(S["early"], S["mid"], S["late"])]
print(f"[단계 비중 {Y[0]}~{Y[-1]}] 해마다 합계",
      f"최소 {min(sums)}, 최대 {max(sums)}")
for k in ("early", "mid", "late"):
    a = S[k]
    print(f"  {k:5s} {Y[0]} {a[0]:5.1f}% → {Y[-1]} {a[-1]:5.1f}% "
          f"(d = {a[-1] - a[0]:+.1f}%p)")

# 4) 국내 벤처투자조합과 모태펀드 자조합
vt, fof = kr["vt"], kr["fof"]
print(f"[조합 {vt['asof']}] {vt['n']:,}개,",
      f"결성총액 합 {sum(vt['amt']):.1f}조원")
yc = zip(vt["years"][-5:], vt["count"][-5:])
print("  등록연도 마지막 다섯 해:", " ".join(f"{y}:{c}" for y, c in yc))
print(f"[모태 자조합] {fof['n']:,}개, 대표 운용사 {fof['gp_n']}곳")
print("  상위 3:", [f"{g} {c}" for g, c in fof["gp_top"][:3]])

# 5) 만기 구조: 건수가 가장 많은 해와 금액이 가장 큰 해
iy = max(range(len(mat["n"])), key=lambda i: mat["n"][i])
ia = max(range(len(mat["amt"])), key=lambda i: mat["amt"][i])
print(f"[만기 {mat['asof']}] 전체 {mat['total']:,}개 중 연도가 있는 "
      f"{sum(mat['n']):,}개")
print(f"  건수 최다 {mat['years'][iy]}년 {mat['n'][iy]}개, "
      f"금액 최대 {mat['years'][ia]}년 {mat['amt'][ia]:.1f}조원")
print("  2026~2028년 만기 합:", sum(mat["n"][1:4]), "개")
