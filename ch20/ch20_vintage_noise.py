"""20장 (합성 자료): 빈티지마다 성장률이 다르면 나눠 담기가 무엇을 바꾸나.
화면 모형은 모든 빈티지에 같은 성장률을 주므로 끝값이 같다.
여기서는 해마다 성장률에 잡음을 더해(가상) 끝값과 최대 묶임의 퍼짐을 본다.
표준 라이브러리와 numpy 만 쓴다. 사이트 소스는 필요 없다."""
import numpy as np

RAMP = [1, 1.32, 2, 2, 2]
PE = {"r": 0.25, "g": 0.12, "L": 10, "B": 2.5}   # 화면의 사모주식 가정


def sim_one(C, p, N, g_path):
    """simOne 과 같되 성장률을 해마다 g_path[y] 로 바꾼다."""
    nav, unf, out = 0.0, C, []
    for y in range(1, N + 1):
        rp = RAMP[y - 1] if y <= len(RAMP) else 2
        call = min(1, p["r"] * rp) * unf if y <= 6 else 0.0
        gr = nav * (1 + g_path[y - 1])
        rd = 1 if y >= p["L"] else (y / p["L"]) ** p["B"]
        dist = min(gr, rd * gr)
        nav = gr + call - dist
        unf -= call
        out.append(dist - call)
    return out


def program(n, market, T=1000.0, N=18):
    """총 약정 T 를 n 해에 나눠 담는다. market[t] 는 달력 연도 t 의 성장률."""
    net = np.zeros(N)
    for v in range(n):
        g = market[v:N]
        net[v:] += np.array(sim_one(T / n, PE, N - v, g))
    cum = np.cumsum(net)
    return cum[-1], -cum.min()


rng = np.random.default_rng(20)
TRIALS = 1000
res = {n: [] for n in (1, 3, 5)}
for _ in range(TRIALS):
    market = (PE["g"] + rng.normal(0, 0.15, 18)).tolist()  # 가상 잡음
    for n in res:
        res[n].append(program(n, market))

flat = program(3, np.full(18, PE["g"]))
print(f"잡음 없음(화면 모형): 끝 누적 {flat[0]:.1f}, 최대 묶임 {flat[1]:.1f}")
print(f"\n합성 시나리오 {TRIALS:,}개, 성장률 = 12% + 정규잡음(표준편차 15%p)")
print(" 나눔 | 끝 누적: 5%  중앙  95%  폭 | 최대 묶임: 중앙  95%")
for n, v in res.items():
    a = np.array(v)
    e5, e50, e95 = np.percentile(a[:, 0], [5, 50, 95])
    m50, m95 = np.percentile(a[:, 1], [50, 95])
    print(f"  {n}년 | {e5:7.0f} {e50:5.0f} {e95:5.0f} {e95 - e5:5.0f} |"
          f" {m50:9.0f} {m95:5.0f}")
a1, a5 = np.array(res[1]), np.array(res[5])
worse = np.mean(a5[:, 0] < a1[:, 0])
print(f"\n5년 나눔의 끝값이 1년 몰아 담기보다 낮은 시나리오 {worse:.0%}")
