"""15장: 금리·국면 묶음의 '금리 민감도'와 '금리 국면별 성장'을
data/series.json(분기 평균 연방기금금리)과 data/pf.json 으로 다시 계산한다."""
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch15/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
rd = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
pf, S = rd("pf.json"), rd("series.json")
PFK = ["pe", "vc", "hf", "re", "abs", "oth"]
NAME = {"pe": "사모주식", "vc": "벤처캐피탈", "hf": "헤지펀드",
        "re": "부동산", "abs": "증권화자산", "oth": "기타 사모"}
Q, dff = pf["quarters"], S["dff_q"]
assert S["quarters_pf"] == Q


def qoq(a):
    return [None if i == 0 or a[i] is None or not a[i - 1]
            else a[i] / a[i - 1] - 1 for i in range(len(a))]


def ols(xs, ys):                          # pages.js 638줄
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    b = sxy / sxx if sxx else 0
    r2 = sxy * sxy / (sxx * syy) if sxx and syy else 0
    return b, my - b * mx, r2


dd = [None] + [dff[i] - dff[i - 1] for i in range(1, len(dff))]
print(f"분기 {Q[0]}~{Q[-1]} ({len(Q)}개), 금리 변화 표본 "
      f"{sum(v is not None for v in dd)}개")
print(f"분기 평균 금리 처음 {dff[0]:.3f}%, 마지막 {dff[-1]:.3f}%")
xs = [x for x in dd if x is not None]
mx = sum(xs) / len(xs)
sdx = (sum((x - mx) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5
print(f"금리 분기 변화 표준편차 {sdx:.2f}%p, "
      f"|변화|<0.1%p 인 분기 {sum(abs(x) < 0.1 for x in xs)}개")
print()
print("유형        기울기(%p/%p)  R²     분기수")
for k in PFK:
    g = qoq(pf["types"][k]["nav"])
    pts = [(dd[i], g[i] * 100) for i in range(len(Q))
           if g[i] is not None and dd[i] is not None]
    b, a, r2 = ols([p[0] for p in pts], [p[1] for p in pts])
    print(f"{NAME[k]:<8} {b:+10.2f}   {r2:6.2f}  {len(pts):5d}")

# 국면: 금리를 정렬해 1/3, 2/3 자리 값을 경계로(pages.js 558-559줄)
v = sorted(x for x in dff if x is not None)
c1, c2 = v[len(v) // 3], v[len(v) * 2 // 3]
reg = [0 if x < c1 else 1 if x < c2 else 2 for x in dff]
print()
print(f"국면 경계 c1={c1:.3f}%, c2={c2:.3f}% (화면은 소수 1자리)")
G = {k: qoq(pf["types"][k]["nav"]) for k in PFK}
cnt = [sum(1 for i, r in enumerate(reg) if r == j
           and any(G[k][i] is not None for k in PFK)) for j in range(3)]
print(f"국면별 분기 수(성장값이 있는 분기) 낮음 {cnt[0]}, 중간 {cnt[1]}, "
      f"높음 {cnt[2]}")
print()
print("유형        낮은 금리  중간 금리  높은 금리   (분기 평균 성장)")
for k in PFK:
    row = []
    for j in range(3):
        xs = [G[k][i] for i in range(len(Q))
              if reg[i] == j and G[k][i] is not None]
        row.append(sum(xs) / len(xs) if len(xs) >= 5 else None)
    print(f"{NAME[k]:<8}" + "".join(f"{x:10.1%}" for x in row))
print()
print("가장 크게 뛴 한 분기를 뺀 사모주식 국면 평균")
g = G["pe"]
top = max(range(1, len(Q)), key=lambda i: g[i])
for j, nm in enumerate(["낮음", "중간", "높음"]):
    xs = [g[i] for i in range(1, len(Q)) if reg[i] == j and i != top]
    print(f"  {nm}: {sum(xs) / len(xs):.1%} (뺀 분기 {Q[top]} "
          f"{g[top]:.1%}, 국면 {reg[top]})")
print()
for j, nm in enumerate(["낮음", "중간", "높음"]):
    qs = [Q[i] for i in range(len(Q)) if reg[i] == j]
    runs, s = [], qs[0]
    for a, b in zip(qs, qs[1:] + [None]):
        if b is None or Q.index(b) != Q.index(a) + 1:
            runs.append(s if s == a else f"{s}~{a}")
            s = b
    print(f"{nm}: " + ", ".join(runs))
print("경계 근처 분기:")
for i in range(len(Q)):
    if abs(dff[i] - c1) < 0.03 or abs(dff[i] - c2) < 0.03:
        print(f"  {Q[i]} {dff[i]:.3f}% -> "
              f"{['낮음', '중간', '높음'][reg[i]]}")
