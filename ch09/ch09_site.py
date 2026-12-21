# ch09_site.py — 9장: 헤지펀드 탭의 구조 지표를 사이트 자료에서 다시 계산한다.
# pf.json(Form PF), extra.json(파생 비중·설립지), perf.json(성과 표)을 읽는다.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch09/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
pf, ex, perf = J("pf.json"), J("extra.json"), J("perf.json")
Q, T = pf["quarters"], pf["types"]
PFK = ["pe", "vc", "hf", "re", "abs", "oth"]          # pages.js 의 PFK
last_ = lambda a: next((x for x in reversed(a) if x is not None), None)

hf = T["hf"]
print(f"[Form PF {Q[0]}~{Q[-1]}, {len(Q)}개 분기]")
print(f"  헤지펀드 {hf['n'][-1]:,.0f}개, 총자산 {hf['gav'][-1]:,.0f}B, "
      f"순자산 {hf['nav'][-1]:,.0f}B, 차입 {hf['borrow_pct'][-1]*100:.1f}%")

# 1) 차입 화면 결론 문장(lev.c): 헤지펀드와 사모주식의 마지막 차입 비율
a, b = last_(hf["borrow_pct"]), last_(T["pe"]["borrow_pct"])
print(f"  lev.c → 헤지펀드 {a*100:.0f}%, 사모주식 {b*100:.0f}%")

# 2) 유동성 화면 막대(drawLg): 총자산 ÷ 순자산, 마지막 분기, 큰 순서
lg = sorted(((k, last_(T[k]["gav"]) / last_(T[k]["nav"])) for k in PFK),
            key=lambda x: -x[1])
print("  총자산÷순자산:", ", ".join(f"{k} {v:.2f}x" for k, v in lg))
i0 = Q.index("2013Q1")
print(f"  헤지펀드 {Q[i0]} {hf['gav'][i0] / hf['nav'][i0]:.2f}x → "
      f"{Q[-1]} {hf['gav'][-1] / hf['nav'][-1]:.2f}x")

# 3) 상위 집중도(표 6.3)
for k, v in pf["hf_top_nav_share"].items():
    print(f"  {k:8s} {Q[0]} {v[0]*100:5.1f}% → {Q[-1]} {v[-1]*100:5.1f}%")

# 4) 순자산 배수와 연율: 12년으로 나눌 때와 실제 분기 수로 나눌 때
yrs = (len(Q) - 1) / 4
for k in ("hf", "pe"):
    m = T[k]["nav"][-1] / T[k]["nav"][0]
    print(f"  {k} 순자산 배수 {m:.2f}배, 연율(12년)",
          f"{(m**(1/12)-1)*100:.1f}%, 연율({yrs:.2f}년)",
          f"{(m**(1/yrs)-1)*100:.1f}%")

# 5) 파생 비중(표 5.3, 순자산 대비)과 Form D 설립지(최근 4개 분기)
d = ex["deriv_pct"]
print(f"  파생/순자산 헤지펀드 {d['quarters'][0]} {d['hf'][0]*100:.0f}% → "
      f"{d['quarters'][-1]} {d['hf'][-1]*100:.0f}%,",
      f"사모주식 {d['pe'][-1]*100:.1f}%")
dm = ex["dom"]["hf"]
qd = ex["dom"]["quarters"]
print(f"  Form D 설립지({qd[0]}~{qd[-1]}, {dm['total']:,}건):")
print("   ", ", ".join(f"{n} {c / dm['total'] * 100:.1f}%"
                    for n, c in dm["top"][:3]))

# 6) 성과 표에 헤지펀드 칸이 있는가
print("  perf.json 유형 칸:", list(perf["src"]["calpers"]["cls"]))
