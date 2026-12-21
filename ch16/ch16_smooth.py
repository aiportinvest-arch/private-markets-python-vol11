"""16장: 합성 자료. 분기 표본 18개로 잰 변동성(표준편차 x 2)이
얼마나 흔들리는지, 평가로 매끄러워진 순자산이 변동성을 얼마나 줄여
보이는지 본다. 실제 종목 자료가 아니다."""
import numpy as np

rng = np.random.default_rng(16)
DAYS_Q, NQ, SIG = 63, 19, 0.30          # 분기 63거래일, 분기말 19개
n_days = DAYS_Q * (NQ - 1)


def one_path():
    r = rng.normal(0.08 / 252, SIG / np.sqrt(252), n_days)
    px = 100 * np.exp(np.concatenate([[0.0], np.cumsum(r)]))
    return r, px[::DAYS_Q]               # 일 수익률, 분기말 가격 19개


def qvol(q):                             # bdcStats 와 같은 식
    ch = q[1:] / q[:-1] - 1
    return ch.std(ddof=1) * 2


def smooth(q, a):                        # 평가 순자산: 시장값을 a 만큼 반영
    s = [q[0]]
    for v in q[1:]:
        s.append((1 - a) * s[-1] + a * v)
    return np.array(s)


def maxdd(q):
    return (q / np.maximum.accumulate(q) - 1).min()


r, q = one_path()
print(f"참 변동성 {SIG:.0%}, 경로 하나")
print(f"  일 수익률 x sqrt(252): {r.std(ddof=1) * np.sqrt(252):.1%}")
print(f"  분기 변화 18개 x 2   : {qvol(q):.1%}")
for a in (1.0, 0.5, 0.25):
    s = smooth(q, a)
    print(f"  반영률 {a:4.2f}: 변동성 {qvol(s):5.1%}, "
          f"최대 낙폭 {maxdd(s):6.1%}")

est_d, est_q, est_s = [], [], []
for _ in range(2000):
    r, q = one_path()
    est_d.append(r.std(ddof=1) * np.sqrt(252))
    est_q.append(qvol(q))
    est_s.append(qvol(smooth(q, 0.25)))
pc = lambda a: np.percentile(a, [5, 50, 95]) * 100
print("\n경로 2,000개, 추정값의 5%·50%·95% 분위")
for lab, a in (("일 x sqrt(252)", est_d), ("분기 x 2", est_q),
               ("평가(0.25) x 2", est_s)):
    p5, p50, p95 = pc(a)
    print(f"  {lab:<15} {p5:5.1f}% {p50:5.1f}% {p95:5.1f}%")
ratio = np.median(np.array(est_q) / np.array(est_s))
print(f"  시장값 대 평가값 변동성 배수(중앙): {ratio:.1f}")

# 같은 위험의 다섯 종목: 분기 변동성 순위는 우연이 정한다
first = np.zeros(5, int)
for _ in range(2000):
    v = [qvol(one_path()[1]) for _ in range(5)]
    first[int(np.argmin(v))] += 1
print("\n참 변동성이 같은 5종목, '변동성 가장 낮음' 1위 횟수:",
      first.tolist())
