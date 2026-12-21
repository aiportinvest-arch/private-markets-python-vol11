"""14장: 같은 가상 자산 경로를 (1) 평가로 매끄럽게 한 순자산,
(2) 차입을 얹은 순자산으로 바꿔 typeRisk·꼬리 지표를 견준다.
자료는 전부 합성(난수 고정)이다. numpy 를 쓴다."""
import numpy as np

rng = np.random.default_rng(14)
N = 52                                   # Form PF 와 같은 분기 수
r = rng.normal(0.02, 0.06, N - 1)        # 가상 자산 분기 수익률
r[30:33] = [-0.12, -0.08, -0.05]         # 한 번의 급락을 심는다


def path(rets, start=100.0):
    return start * np.concatenate([[1.0], np.cumprod(1 + rets)])


def smooth(rets, a=0.25):
    """평가가 시장을 늦게 따라간다: 이번 분기 평가 = a*시장 + (1-a)*지난 평가."""
    out, prev = [], 0.0
    for x in rets:
        prev = a * x + (1 - a) * prev
        out.append(prev)
    return np.array(out)


def lever(rets, L, cost=0.01):
    """총자산÷순자산 = L 을 분기마다 다시 맞춘다(차입 이자 분기 cost)."""
    return L * rets - (L - 1) * cost


def quant(a, p):                          # pages.js 621줄과 같은 식
    s = np.sort(a)
    k = (len(s) - 1) * p
    f = int(np.floor(k))
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def type_risk(nav):                       # pages.js 639줄과 같은 지표
    g = nav[1:] / nav[:-1] - 1
    dd = nav / np.maximum.accumulate(nav) - 1
    return dict(vol=g.std(ddof=1) * 2, worst=g.min(), dd=dd.min(),
                neg=(g < 0).mean(), p5=quant(g, 0.05))


cases = {
    "자산 그대로": r,
    "평가로 매끄럽게": smooth(r),
    "차입 1.10배": lever(r, 1.10),
    "차입 2.41배": lever(r, 2.41),
    "차입 2.78배": lever(r, 2.78),
}
print("경로            변동(연)  최악분기  최대낙폭  감소비중  하위5%")
for name, g in cases.items():
    k = type_risk(path(g))
    print(f"{name:<12} {k['vol']:8.1%} {k['worst']:9.1%} {k['dd']:9.1%}"
          f" {k['neg']:8.0%} {k['p5']:8.1%}")

g = smooth(r)
print()
print("quant 와 numpy.quantile(linear) 비교:",
      all(abs(quant(g, p) - np.quantile(g, p)) < 1e-12
          for p in (0.05, 0.25, 0.5, 0.75)))
print("1차 자기상관  자산 그대로 "
      f"{np.corrcoef(r[1:], r[:-1])[0, 1]:+.2f}, 매끄럽게 "
      f"{np.corrcoef(g[1:], g[:-1])[0, 1]:+.2f}")
