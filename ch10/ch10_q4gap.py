"""10장: 분기 값(80~100일) 고르기가 4분기를 비우는지 사이트 자료로 세고,
build_pik.py 의 '연간 - (1~3분기 합)' 보충을 합성 숫자로 따라간다."""
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch10/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
S = json.loads((ROOT / "data/series.json").read_text(encoding="utf-8"))
Q = S["quarters_fin"]

# 1) 분기 라벨별로 값이 있는 칸 수 (BDC 20곳)
for key in ("nav", "nii", "div"):
    c, tot = Counter(), Counter()
    for d in S["bdc"].values():
        for q, v in zip(Q, d[key]):
            tot[q[-2:]] += 1
            c[q[-2:]] += v is not None
    print(f"{key:>4}: " + "  ".join(f"{k} {c[k]}/{tot[k]}"
                                    for k in ("Q1", "Q2", "Q3", "Q4")))
# 종목별 순투자이익 칸: 숫자 = 값이 있는 분기, x = 빈 분기
print("순투자이익 칸(2022Q1~):")
for t, d in S["bdc"].items():
    row = "".join("x" if v is None else q[-1] for q, v in zip(Q, d["nii"]))
    if row.replace("123x", "") != "123":
        print(f"  {t:<5} {row}")
print("  나머지 곳은 모두 123x123x123x123x123")
miss = [t for t, d in S["bdc"].items() if d["nii"][-1] is None]
print("마지막 분기", Q[-1], "순투자이익이 빈 곳:", ", ".join(miss))

# 2) 표의 '연환산 순투자이익/순자산'은 두 값의 기준일을 맞추는가
MG = json.loads((ROOT / "data/mgr.json").read_text(encoding="utf-8"))
for r in MG["bdc"]:
    n, e = r["nii_q"], r["equity"]
    if not n or not e or n["d"] != e["d"]:
        print(f"  {r['t']:<5} 순투자이익 {n['d'] if n else '없음'}"
              f" / 자기자본 {e['d'] if e else '없음'} → {r['nii_roe']}")

# 3) pik.json 은 만들어지지만 화면 코드가 읽는가
pages = (ROOT / "app/pages.js").read_text(encoding="utf-8")
pik = json.loads((ROOT / "data/pik.json").read_text(encoding="utf-8"))
print("pik.json 종목 수", len(pik["pik"]),
      "/ pages.js 안의 'pik' 글자 수", pages.count("pik"))

# 4) 합성 자료: build_pik.flows 의 4분기 보충
#    1~3분기는 분기 신고값, 4분기는 연간 신고값에서 뺀다.
qv = {"2024Q1": 100.0, "2024Q2": 104.0, "2024Q3": 107.0}
av = {"2024": 420.0}
st = {}
for q in (1, 2, 3, 4):
    lab = f"2024Q{q}"
    if lab in qv:
        st[lab] = qv[lab]
    elif q == 4 and all(f"2024Q{k}" in qv for k in (1, 2, 3)):
        st[lab] = av["2024"] - sum(qv[f"2024Q{k}"] for k in (1, 2, 3))
print("합성: 보충한 4분기", st["2024Q4"])
# 2분기 값을 정정했는데 분기 칸은 처음 값을 그대로 쓴 경우
qv_old = dict(qv, **{"2024Q2": 98.0})
q4_bad = av["2024"] - sum(qv_old[f"2024Q{k}"] for k in (1, 2, 3))
print("합성: 정정 전 2분기 값이 섞이면 4분기", q4_bad,
      f"(차이 {q4_bad - st['2024Q4']:+.1f}, 4분기에만 몰린다)")
