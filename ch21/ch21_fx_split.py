"""21장 (합성 자료): 달러 펀드 지분의 원화 손익을 '달러 손익'과 '환율 몫'으로 나눈다.
화면 항목 '환율과 외화 수익'의 뜻을 숫자로 보이는 예시다.
환율·금액은 모두 가상의 값이고, 어떤 세금 계산 방식도 흉내 내지 않는다."""


def split(usd0, fx0, usd1, fx1):
    """usd0 를 환율 fx0 에 사서 usd1 을 환율 fx1 에 돌려받는다."""
    krw = usd1 * fx1 - usd0 * fx0
    usd_part = (usd1 - usd0) * fx0          # 환율이 그대로였다면
    fx_part = usd1 * (fx1 - fx0)            # 나머지는 환율 몫
    return krw, usd_part, fx_part


print("달러 100을 환율 1,300원에 넣은 지분 (원화 단위: 천 원, 가상)")
print(" 회수 달러  회수 환율 | 원화 손익 = 달러 손익 + 환율 몫")
for usd1 in (90, 100, 115):
    for fx1 in (1200, 1300, 1450):
        k, u, f = split(100, 1300, usd1, fx1)
        print(f"   {usd1:5}    {fx1:6,} | {k:+8,.0f} = {u:+8,.0f}"
              f" + {f:+8,.0f}")

print("\n달러로는 잃었는데 원화로는 번 칸, 그 반대 칸")
for usd1 in (90, 100, 115):
    for fx1 in (1200, 1300, 1450):
        k, u, f = split(100, 1300, usd1, fx1)
        if (u < 0 < k) or (k < 0 < u):
            print(f"  회수 {usd1}달러, 환율 {fx1:,}: 달러 {u:+,.0f}"
                  f" / 원화 {k:+,.0f}")

# 분배를 여러 번 받을 때: 받을 때마다 그날 환율로 원화가 정해진다.
calls = [(-40, 1250), (-35, 1320), (-25, 1380)]           # 납입(달러, 환율)
dists = [(30, 1290), (45, 1410), (50, 1350)]              # 분배(달러, 환율)
usd_net = sum(u for u, _ in calls + dists)
krw_net = sum(u * fx for u, fx in calls + dists)
avg_in = sum(u * fx for u, fx in calls) / sum(u for u, _ in calls)
print(f"\n여러 번 납입·분배: 달러 순손익 {usd_net:+} 달러,\n  "
      f"원화 순손익 {krw_net:+,.0f} 천 원")
print(f"  납입 평균 환율 {avg_in:,.1f}원으로만 바꿨다면 "
      f"{usd_net * avg_in:+,.0f} 천 원")
print(f"  차이 {krw_net - usd_net * avg_in:+,.0f} 천 원은 날짜별 환율에서 나온다")
