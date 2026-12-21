"""18장: 관계 묶음(상관·집중·거시 상관)을 사이트 자료로 다시 계산한다.
corrf 는 pages.js 의 줄을 그대로 node 로도 돌려 값을 맞춘다."""
import json, os, shutil, subprocess, sys
import statistics as st
from itertools import combinations
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch18/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
load = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
M, S, P = load("market.json"), load("series.json"), load("pf.json")
ok = lambda v: v is not None
chg = lambda a: [a[i] / a[i - 1] - 1 if i and ok(a[i]) and ok(a[i - 1])
                 and a[i - 1] else None for i in range(len(a))]


def corrf(a, b):                    # pages.js corrf 와 같은 규칙
    p = [(x, y) for x, y in zip(a, b) if ok(x) and ok(y)]
    if len(p) < min(8, max(5, int(len(a) * .7))):
        return None
    ma, mb = st.mean(x for x, _ in p), st.mean(y for _, y in p)
    sab = sum((x - ma) * (y - mb) for x, y in p)
    sa = sum((x - ma) ** 2 for x, _ in p)
    sb = sum((y - mb) ** 2 for _, y in p)
    return sab / (sa * sb) ** .5 if sa and sb else None


def matrix(series, W):              # 마지막 창(재생 바 끝 프레임)
    w = {k: v[-W:] for k, v in series.items()}
    return {(a, b): corrf(w[a], w[b]) for a, b in combinations(w, 2)}


def report(lab, series, W):
    m = matrix(series, W)
    v = [x for x in m.values() if ok(x)]
    best = max((x, k) for k, x in m.items() if ok(x))
    print(f"{lab}: 창 {W}, 칸 {len(m)}개 중 빈칸 {len(m) - len(v)},"
          f" 평균 {st.mean(v):.2f}, 최고 {'-'.join(best[1])} {best[0]:.2f}")
    return m


pe = {t: chg(M["qidx"][t]) for t in M["uni"]["pe"]["tk"]}
m_pe = report("사모주식 탭 운용사끼리", pe, 8)
report("사모대출 탭 BDC NAV끼리", {t: chg(d["nav"])
                             for t, d in S["bdc"].items()}, 8)
NM = {"pe": "사모주식", "vc": "벤처", "hf": "헤지펀드", "re": "부동산",
      "abs": "증권화자산", "oth": "기타 사모"}
ty = {NM[k]: chg(P["types"][k]["nav"]) for k in NM}
m_ty = report(f"유형끼리({P['quarters'][-20]}~)", ty, 20)
print("  헤지펀드와의 상관:", ", ".join(
    f"{b if a == '헤지펀드' else a} {v:+.2f}" for (a, b), v in m_ty.items()
    if '헤지펀드' in (a, b)))

L = lambda a: next(v for v in reversed(a) if ok(v))
items = {"credit": [L(d["assets"]) for d in S["bdc"].values()],
         "pe": [r["assets"]["v"] / 1e9 for r in load("mgr.json")["listed"]
                if r.get("assets")],
         "vc": [c for _, c in load("kr.json")["fof"]["gp_top"]]}
for k, x in items.items():
    hhi = sum((v / sum(x)) ** 2 for v in x)
    print(f"HHI {k:<6} {len(x):2d}곳: {hhi * 10000:5.0f}점,"
          f" 실질 개수 {1 / hhi:4.1f}, 최대 비중 {max(x) / sum(x):.0%}")

d = lambda k: [0] + [b / a - 1 for a, b in zip(M["idx"][k], M["idx"][k][1:])]
for u in ("pe", "credit", "vc", "real"):    # 빈 값이 없어 corrXY 와 같다
    key, etf = M["uni"][u]["key"], M["uni"][u]["etf"]
    r = [corrf(d(key), d(z)) for z in ("SPX", "GOLD")]
    r.append(corrf(d(key), M["d10"]))
    print(f"거시 {u:<6} {key:<4} S&P {r[0]:.2f}  금 {r[1]:.2f}"
          f"  10년 금리 {r[2]:+.2f}  ({len(M['days'])}거래일)")

usd = [t for t in M["uni"]["pe"]["tk"] if (M["ccy"].get(t) or "USD") == "USD"]


def avg_chg(tks):                   # syncView: 절반 이상 있을 때만 평균
    out = [None]
    for i in range(1, len(M["quarters"])):
        v = [x for x in (chg(M["qidx"][t])[i] for t in tks) if ok(x)]
        out.append(st.mean(v) if len(v) >= -(-len(tks) // 2) else None)
    return out


cp, cb = avg_chg(usd), avg_chg(M["uni"]["credit"]["tk"])
pair = lambda a, b: [(x, y) for x, y in zip(a, b) if ok(x) and ok(y)]
roll = {M["quarters"][i]: st.correlation(*zip(*pair(cp[i - 7:i + 1],
                                                     cb[i - 7:i + 1])))
        for i in range(8, len(cp))}
lo = min(roll, key=roll.get)
print(f"동조: 미국 운용사 {len(usd)}곳 대 BDC 20곳, 전체"
      f" {st.correlation(*zip(*pair(cp, cb))):.2f}")
print(f"  8분기 창 {len(roll)}개: 처음 {roll[min(roll)]:.2f},"
      f" 최저 {roll[lo]:.2f}({lo}), 마지막 {roll[max(roll)]:.2f}")

node = shutil.which("node")
js = [s.strip() for s in (ROOT / "app/pages.js").read_text(
    encoding="utf-8").splitlines() if s.lstrip().startswith(
    ("const corrf", "const mean", "const NN"))]
if node and len(js) == 3:
    a, b = pe["KKR"][-8:], pe["BX"][-8:]
    code = "\n".join(js) + f"\nconsole.log(corrf({json.dumps(a)},"
    code += f"{json.dumps(b)}))"
    o = subprocess.run([node, "-e", code], capture_output=True,
                       text=True).stdout
    print(f"node 대조 KKR-BX: js {float(o):.6f}, py {corrf(a, b):.6f}")
