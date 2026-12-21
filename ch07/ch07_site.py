# ch07_site.py — 7장: 사이트 자료(perf.json·pf.json·formd.json·kr.json)에서
# 사모주식 탭의 숫자를 다시 꺼내고, build_data.py 의 pens_cls 를
# 소스에서 그대로 떼어 와 펀드 이름 몇 개를 분류해 본다.
import ast, json, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch07/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
pf, fd, perf, kr = J("pf.json"), J("formd.json"), J("perf.json"), J("kr.json")

# 1) Form PF: 펀드 수·순자산·차입, 여섯 유형 합계 대비 비중
T = pf["types"]; six = ["pe", "vc", "hf", "re", "abs", "oth"]
pe = T["pe"]; tot6 = sum(T[k]["nav"][-1] for k in six)
print(f"[Form PF {pf['asof']}] 사모주식 {pe['n'][-1]:,.0f}개, "
      f"순자산 {pe['nav'][-1]:,.0f}B, 총자산 {pe['gav'][-1]:,.0f}B")
print(f"  차입 비율 {pe['borrow_pct'][-1]*100:.1f}%, "
      f"여섯 유형 순자산 중 {pe['nav'][-1]/tot6*100:.1f}%")
m = pe["nav"][-1] / pe["nav"][0]
print(f"  {pf['quarters'][0]}→{pf['asof']} 순자산 배수 {m:.2f}배")

# 2) Form D: 최근 분기 최초 신고, 최근 4개 분기 평균 판매액
c = fd["cls"]["pe"]
n4, s4 = sum(c["n"][-4:]), sum(c["sold"][-4:])
print(f"[Form D {fd['asof']}] 최초 신고 {c['n'][-1]:,}건, "
      f"최근 4분기 {n4:,}건 평균 {s4/n4*1000:.1f}M달러")

# 3) 연기금 표: 유형별 분위수(전체·성숙)
for s in ("calpers", "calstrs"):
    for k in ("buyout", "growth", "all"):
        st = perf["src"][s]["cls"][k]; mt = st["mature"]
        print(f"[{s} {k}] n={st['n']} n_irr={st['n_irr']}"
              f" IRR={st['irr']}")
        print(f"   성숙 n={mt['n']} IRR={mt['irr']}")

# 4) 국내 PEF 순자산 1년 변화(월말)
a = kr["nav"]["private"]["PEF"]
print(f"[금융위 {kr['nav']['asof']}] PEF {a[-1]:.3f}조원, "
      f"12개월 전 {a[-13]:.3f}조원, 변화 {(a[-1]/a[-13]-1)*100:.1f}%")

# 5) build_data.py 에서 정규식과 pens_cls 를 그대로 떼어 와 실행
src = (ROOT / "pipeline" / "build_data.py").read_text(encoding="utf-8")
want = {"SEC_RE", "CRED_RE", "REAL_RE", "VC_RE", "GROW_RE", "pens_cls"}
keep = []
for node in ast.parse(src).body:
    names = {getattr(t, "id", None) for t in getattr(node, "targets", [])}
    if names & want or getattr(node, "name", None) in want:
        keep.append(ast.get_source_segment(src, node))
ns = {"re": re}
exec("\n".join(keep), ns)
print("떼어 온 정의:", len(keep), "개")
for n in ["Alpha Capital Partners VII", "Beta Growth Equity Fund III",
          "Gamma Credit Opportunities II", "Delta Energy Partners IV",
          "Epsilon Secondary Fund", "Zeta Growth Credit Fund",
          "Eta Ventures Growth II", "Theta Infrastructure Partners"]:
    print(f"  {n:32s} → {ns['pens_cls'](n)}")
