# ch08_try.py — 8장 직접 해 볼 것 (합성 자료).
# (1) 오른쪽으로 늘어진 분포(벤처 모양)와 좌우가 비슷한 분포(바이아웃 모양)의
#     평균·중앙값·25~75% 구간을 견준다.
# (2) Form D 판매액 빈칸을 0으로 채울 때(build_data.py 의 `or 0.0`)
#     평균이 얼마나 내려가는지 본다.
# (3) 빈티지가 어린 펀드만 모이면 DPI 중앙값이 0이 되는 것을 본다.
# 모두 난수로 만든 합성 자료다. 실제 펀드·신고 값이 아니다.
import numpy as np

rng = np.random.default_rng(8)
def q3(a):
    return np.percentile(a, [25, 50, 75])   # 선형 보간: 사이트 pct 와 같은 방식

# (1) 표본 54개씩
vc = np.expm1(rng.normal(0.15, 0.6, 54)) * 35       # 늘어진 꼬리
bo = rng.normal(13.0, 7.0, 54)                          # 좌우 대칭
for name, a in (("벤처 모양", vc), ("바이아웃 모양", bo)):
    p = q3(a)
    print(f"{name:7s} 평균 {a.mean():6.1f}%  중앙값 {p[1]:6.1f}%  "
          f"구간 {p[0]:6.1f}~{p[2]:6.1f}% (폭 {p[2] - p[0]:5.1f}%p)")
top5 = np.sort(vc)[-5:]
print(f"벤처 모양 상위 5개 평균 {top5.mean():.1f}%, 나머지 49개 평균 "
      f"{np.sort(vc)[:-5].mean():.1f}%")

# (2) 신고 1,000건, 판매액(백만 달러)은 로그정규.
#     30%는 판매액 칸이 비어 있다고 가정한다.
sold = np.exp(rng.normal(1.0, 1.2, 1000))
blank = rng.random(1000) < 0.30
filled0 = np.where(blank, 0.0, sold)                    # 사이트 방식
print()
print(f"모든 신고의 실제 평균 {sold.mean():.2f}M")
print(f"빈칸을 0으로 채운 평균 {filled0.mean():.2f}M "
      f"(분모 {len(filled0)}건)")
print(f"빈칸을 뺀 평균        {sold[~blank].mean():.2f}M "
      f"(분모 {int((~blank).sum())}건)")

# (3) DPI: 펀드 나이별로 분배가 시작되는 시점을 가정
ages = np.concatenate([rng.integers(0, 4, 48), rng.integers(10, 18, 6)])
grown = np.clip(rng.normal(0.25 * ages - 1.5, 0.6), 0, None)
dpi = np.where(ages < 5, 0.0, grown)
dpi = np.where((ages >= 3) & (ages < 5), 0.01, dpi)
print()
print(f"펀드 {len(ages)}개 중 4년 이하 {int((ages <= 4).sum())}개")
print("전체 DPI 분위 [25, 50, 75]:", np.round(q3(dpi), 2))
print("10년 이상 DPI 분위        :", np.round(q3(dpi[ages >= 10]), 2))
