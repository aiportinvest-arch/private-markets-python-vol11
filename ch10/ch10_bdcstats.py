"""10장: pages.js 의 bdcStats 를 파이썬으로 옮겨 합성 자료에 돌린다.
합성 자료(가상의 BDC 세 곳)다. 실제 종목 값이 아니다."""
import math
import statistics

# 분기 라벨 12개, None 은 공시가 없는 분기
Q = [f"{y}Q{q}" for y in (2023, 2024, 2025) for q in (1, 2, 3, 4)]
SRC = {
    "A": [10.0, 10.1, 10.2, 10.1, 10.2, 10.3, 10.1, 10.0,
          10.2, 10.3, 10.4, 10.3],
    "B": [12.0, 11.8, 11.3, 10.6, None, None, 9.6, 10.4,
          11.0, 11.4, 11.6, 11.5],
    "C": [9.0, 9.1, None, None, 9.2, None, None, 9.0,
          None, 9.1, None, 9.2],
}


def bdc_stats(src, cut=math.inf, loose=False):
    out = []
    for tk, nav in src.items():
        idx = [i for i, v in enumerate(nav) if v is not None and i <= cut]
        if len(idx) < (5 if loose else 8):
            out.append({"tk": tk, "n": len(idx), "skip": True})
            continue
        navs = [nav[i] for i in idx]
        pk, dd = -math.inf, []
        for v in navs:
            pk = max(pk, v)
            dd.append(v / pk - 1)
        # 이웃한 분기끼리만 변화율을 잰다
        ch = [navs[k] / navs[k - 1] - 1 for k in range(1, len(idx))
              if idx[k] == idx[k - 1] + 1]
        n = idx[-1] - idx[0]
        cagr = (navs[-1] / navs[0]) ** (4 / n) - 1 if n > 0 else None
        need = 4 if loose else 6
        vol = statistics.stdev(ch) * 2 if len(ch) >= need else None
        out.append({"tk": tk, "n": len(idx), "skip": False,
                    "maxdd": min(dd), "curdd": dd[-1],
                    "worst": min(ch) if ch else None, "vol": vol,
                    "cagr": cagr, "nch": len(ch)})
    return out


def pct(v):
    return "   -   " if v is None else f"{v * 100:+6.1f}%"


print("합성 자료: 가상 BDC 3곳, 분기", Q[0], "~", Q[-1])
print("종목 분기수 변화수  최대낙폭  현재낙폭  최악분기   변동성   연평균")
for r in bdc_stats(SRC):
    if r["skip"]:
        print(f"{r['tk']:>3} {r['n']:>6}  (8분기 미만이라 제외)")
        continue
    print(f"{r['tk']:>3} {r['n']:>6} {r['nch']:>6} {pct(r['maxdd'])} "
          f"{pct(r['curdd'])} {pct(r['worst'])} {pct(r['vol'])} "
          f"{pct(r['cagr'])}")

# 빈 분기를 건너뛴 변화를 섞으면 B 의 최악 분기가 어떻게 바뀌나
b = [v for v in SRC["B"] if v is not None]
mixed = [b[k] / b[k - 1] - 1 for k in range(1, len(b))]
print("B: 이웃 분기만 쓴 최악 분기",
      pct(bdc_stats(SRC)[1]["worst"]).strip())
print("B: 빈칸을 건너뛰어 섞은 최악 분기", pct(min(mixed)).strip(),
      "/ 최대 상승", pct(max(mixed)).strip())

