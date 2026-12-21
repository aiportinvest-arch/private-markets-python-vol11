"""16장: 순위 화면(rankView)의 bdcStats 계산을 파이썬으로 옮겨
사모주식 탭(분기말 주가 지수)과 사모대출 탭(BDC 주당 NAV)에 돌린다."""
import json
import os
import statistics as st
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch16/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
load = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
M, S = load("market.json"), load("series.json")
Q = S["quarters_fin"]


def ok(v):
    return v is not None


def bdc_stats(src, cut=10**9, loose=False):
    out = []
    for tk, nav in src.items():
        idx = [i for i, v in enumerate(nav) if ok(v) and i <= cut]
        if len(idx) < (5 if loose else 8):
            continue
        navs = [nav[i] for i in idx]
        pk, dd = float("-inf"), []
        for v in navs:
            pk = max(pk, v)
            dd.append(v / pk - 1)
        ch = [navs[k] / navs[k - 1] - 1 for k in range(1, len(idx))
              if idx[k] == idx[k - 1] + 1]
        n = idx[-1] - idx[0]
        cagr = (navs[-1] / navs[0]) ** (4 / n) - 1 if n > 0 else None
        vol = st.stdev(ch) * 2 if len(ch) >= (4 if loose else 6) else None
        out.append(dict(tk=tk, cagr=cagr, vol=vol, maxdd=min(dd),
                        curdd=dd[-1], n=len(idx)))
    return out


def ratio(b):
    return b["cagr"] / b["vol"] if b["vol"] else None


ccy = lambda tk: M["ccy"].get(tk) or "USD"      # pages.js ccyOf 와 같다
pe = {tk: M["qidx"][tk] for tk in M["uni"]["pe"]["tk"]}
B = sorted(bdc_stats(pe), key=lambda b: -b["cagr"])
print(f"사모주식 탭: {len(B)}곳, {Q[0]}~{Q[-1]} 분기말 주가 지수")
print(" 순위 티커       통화  연평균   변동성   최대낙폭  비율")
for r, b in enumerate(B, 1):
    print(f" {r:3d}  {b['tk']:<10} {ccy(b['tk']):<4}"
          f" {b['cagr']*100:+6.1f}% {b['vol']*100:6.1f}%"
          f" {b['maxdd']*100:7.1f}%  {ratio(b):5.2f}")
for k in ("cagr", "vol", "maxdd"):
    v = [b[k] * 100 for b in B]
    print(f" {k:<6} 범위 {min(v):6.1f}% ~ {max(v):6.1f}%")
top = sorted(B, key=lambda b: -ratio(b))[:3]
print(" 비율 1~3위:", ", ".join(f"{b['tk']} {ratio(b):.2f}" for b in top))

# 재생 바 첫 프레임(off = 8 → 2024Q1)은 loose 기준으로 다시 계산한다
for c in (8, 12):
    E = sorted(bdc_stats(pe, c, True), key=lambda b: -b["cagr"])
    gone = sorted(set(pe) - {b["tk"] for b in E})
    print(f"\n{Q[c]} 시점 순위(loose): {len(E)}곳, 빠진 종목 {gone}")
    print("  1~3위:", ", ".join(f"{b['tk']} {b['cagr']*100:+.1f}%"
                                for b in E[:3]))

# 겹쳐 비교(cmpView) 첫 화면의 세 곳: 분기 변화율 상관(짝 5개 이상)
g = {t: [b / a - 1 if a and b else None for a, b in zip(v, v[1:])]
     for t, v in pe.items()}
for a, b in (("KKR", "BX"), ("KKR", "APO"), ("BX", "APO")):
    p = [(x, y) for x, y in zip(g[a], g[b]) if ok(x) and ok(y)]
    r = st.correlation([x for x, _ in p], [y for _, y in p])
    print(f"{a}-{b} 상관 {r:.2f} (n={len(p)})")

# 프로필 카드의 두 부채 지표: 부채비율(mgr.json)과 부채÷자본(dart.json)
r = next(x for x in load("mgr.json")["listed"] if x["t"] == "KKR")
a, li, eq = (r[k]["v"] / 1e9 for k in ("assets", "liab", "equity"))
de = load("dart.json")["corps"]["KKR"]["de"][-1]
print(f"KKR 부채÷자산 {li / a:.0%}, 부채÷자본 {li / eq:.2f}배 (카드 {de:.2f}배),"
      f" 둘 다 아닌 몫 {(a - li - eq) / a:.0%}")

# 순투자이익 순위(bdcRaceView)의 '순투자이익 ÷ 총자산(연환산)'
ni = {t: d["nii"][-1] * 4 / d["assets"][-1] * 100
      for t, d in S["bdc"].items() if ok(d["nii"][-1]) and d["assets"][-1]}
top = sorted(ni.items(), key=lambda x: -x[1])
print(f"\n{Q[-1]} 순투자이익 ÷ 총자산(연환산): {len(ni)}곳")
print("  1~3위", ", ".join(f"{t} {v:.1f}%" for t, v in top[:3]),
      f"/ 꼴찌 {top[-1][0]} {top[-1][1]:.1f}%")

# 사모대출 탭: 주당 NAV 와 같은 20곳의 분기말 주가 지수
nav = {tk: d["nav"] for tk, d in S["bdc"].items()}
px = {tk: M["qidx"][tk] for tk in nav}
vn = [b["vol"] for b in bdc_stats(nav)]
vp = [b["vol"] for b in bdc_stats(px)]
mn, mp = st.median(vn) * 100, st.median(vp) * 100
print(f"\nBDC {len(vn)}곳 변동성 중앙값: 주당 NAV {mn:.1f}%,"
      f" 주가 지수 {mp:.1f}% (배수 {mp / mn:.1f})")
dn = [b["maxdd"] for b in bdc_stats(nav)]
dp = [b["maxdd"] for b in bdc_stats(px)]
print(f"최대 낙폭 중앙값: 주당 NAV {st.median(dn)*100:.1f}%,"
      f" 주가 지수 {st.median(dp)*100:.1f}%")
