# ch07_try.py — 7장 직접 해 볼 것 (합성 자료).
# build_data.py 의 pct·q3(표본 5개 미만이면 None)와 빈티지 묶음 BUCK 을
# 그대로 옮겨, 가짜 바이아웃 펀드 60개의 IRR 분위수를
# '전체'와 '성숙(빈티지 2020년 이하)'으로 나눠 본다.
# 숫자는 모두 난수로 만든 합성 자료다. 실제 펀드 값이 아니다.
import random

MINN = 5
def pct(a, p):
    a = sorted(a); k = (len(a) - 1) * p; f = int(k); c = min(f + 1, len(a) - 1)
    return a[f] + (a[c] - a[f]) * (k - f)
def q3(a):
    if len(a) < MINN:
        return None
    return [round(pct(a, .25), 3), round(pct(a, .5), 3), round(pct(a, .75), 3)]
BUCK = [("≤2009", 0, 2009), ("2010–14", 2010, 2014), ("2015–18", 2015, 2018),
        ("2019–21", 2019, 2021), ("2022–24", 2022, 2024), ("2025+", 2025, 9999)]

rng = random.Random(7)
ASOF = 2026
funds = []
for i in range(60):
    v = 2006 + int(20 * rng.random() ** 0.6)   # 최근 빈티지가 많게
    age = ASOF - v
    final = rng.gauss(13.0, 6.0)          # 다 자란 뒤의 IRR(가정)
    # J커브 가정: 4년 이하 펀드는 수수료·미실현 때문에 아래로 끌린다
    j = -16.0 * max(0, 4 - age) / 4
    noise = rng.gauss(0, 3.0) * (1 + max(0, 6 - age) / 3)
    funds.append((v, round(final + j + noise, 1)))

all_irr = [x for _, x in funds]
mat_irr = [x for v, x in funds if v <= 2020]
print(f"펀드 {len(funds)}개 (성숙 {len(mat_irr)}개, 2021년 이후 "
      f"{len(funds) - len(mat_irr)}개)")
print("전체 IRR 분위 [25, 50, 75]:", q3(all_irr))
print("성숙 IRR 분위 [25, 50, 75]:", q3(mat_irr))
print()
print("빈티지 묶음   n   중앙값")
for b, lo, hi in BUCK:
    xs = [x for v, x in funds if lo <= v <= hi]
    q = q3(xs)
    med = f"{q[1]:6.1f}" if q else "  빈칸"
    print(f"{b:9s} {len(xs):4d}  {med}")
print()
# 표본 수 문턱: 같은 4개라도 None 이 된다
print("4개짜리 묶음의 q3:", q3([10.0, 12.0, 14.0, 16.0]))
print("5개짜리 묶음의 q3:", q3([10.0, 12.0, 14.0, 16.0, 18.0]))
# 분류 순서 바꾸기 실험: 'Growth Credit' 이름이 어느 칸으로 가는가
name = "Zeta Growth Credit Fund"
order_site = ["credit", "growth"]
order_alt = ["growth", "credit"]
hit = {"credit": "Credit" in name, "growth": "Growth" in name}
print("사이트 순서 →", next(k for k in order_site if hit[k]),
      "/ 순서를 바꾸면 →", next(k for k in order_alt if hit[k]))
