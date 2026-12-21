"""1장: 성장률을 읽을 때 생기는 세 가지 착시를 합성 자료로 보인다.
(1) 3년 평균은 산술평균이 아니라 기하평균이다.
(2) 신고 기준 합계는 새로 신고한 펀드가 늘어도 커진다.
(3) 해마다 한 번 뛰는 자료를 직전 분기와 견주면 멈췄다 급등한 것처럼 보인다.
모든 숫자는 합성이다(실제 펀드 자료가 아니다). 표준 라이브러리만 쓴다."""
import random

# (1) 세 해 변화율 -> 3년 평균
r = [0.12, -0.03, 0.20]
prod = 1.0
for x in r:
    prod *= 1 + x
geo = prod ** (1 / 3) - 1
ari = sum(r) / len(r)
print("[1] 세 해 변화율", [f"{x:+.0%}" for x in r])
print(f"    누적 배수 {prod:.4f}")
print(f"    기하평균(화면의 3년 연평균 방식) {geo:.2%}")
print(f"    산술평균 {ari:.2%}  차이 {ari - geo:.2%}p")
# 화면처럼 12분기 전 값과 비교해도 같은 값이 나온다
nav0 = 100.0
nav12 = nav0 * prod
print(f"    (nav12 / nav0)^(1/3) - 1 = {(nav12 / nav0) ** (1 / 3) - 1:.2%}")

# (2) 같은 펀드는 5% 컸는데, 새 신고 펀드가 더해지면 합계는 얼마나 크나
random.seed(7)
old = [random.uniform(0.5, 1.5) for _ in range(100)]     # 작년에 있던 펀드
tot0 = sum(old)
grown = [v * 1.05 for v in old]                          # 같은 펀드 5% 성장
new = [random.uniform(0.5, 1.5) for _ in range(12)]      # 올해 처음 신고
tot1 = sum(grown) + sum(new)
print("\n[2] 합성 펀드 100개 + 올해 새로 신고한 12개")
print(f"    작년 합계 {tot0:.1f}, 올해 합계 {tot1:.1f}")
print(f"    신고 합계 기준 1년 변화 {tot1 / tot0 - 1:+.1%}")
print(f"    같은 펀드만 본 1년 변화 {sum(grown) / tot0 - 1:+.1%}")
print(f"    차이의 원천: 새 신고분 {sum(new):.1f}"
      f" = 작년 합계의 {sum(new) / tot0:.1%}")


# (3) 해마다 4분기에만 10% 뛰는 계단 자료: 직전 분기 비교 vs 4분기 전 비교
nav = [100.0]
for i in range(1, 12):                            # 3년 = 12분기
    nav.append(nav[-1] * (1.10 if i % 4 == 3 else 1.0))
qoq = [nav[i] / nav[i - 1] - 1 for i in range(1, 12)]
yoy = [nav[i] / nav[i - 4] - 1 for i in range(4, 12)]
print("\n[3] 계단 자료(4분기마다 +10%)")
print("    직전 분기 대비:", " ".join(f"{x:.0%}" for x in qoq))
print("    4분기 전 대비 :", " ".join(f"{x:.0%}" for x in yoy))
