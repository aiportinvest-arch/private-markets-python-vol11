"""13장: 수수료 폭포(app/pages.js fees)를 파이썬으로 옮겨 본다.
입력은 모두 가상 값이다. 표준 라이브러리만 쓴다."""


def fees(C=100, T=10, mf=0.02, m=2.0, hu=0.08, ca=0.20, cu=True):
    F = min(C * 0.95, mf * C * T)        # 관리보수 합계
    I = C - F                            # 실제 투자된 돈
    P = I * m                            # 회수액
    Gp = P - I                           # 총수익(투자금 기준)
    prof = P - C                         # 약정액을 돌려준 뒤의 이익
    H = C * ((1 + hu) ** T - 1)          # 허들 금액
    carry = 0.0
    if prof > H and prof > 0:
        carry = min(ca * prof, prof - H) if cu else ca * (prof - H)
    net = P - C - carry
    nm = (P - carry) / C
    drag = (Gp - net) / Gp if Gp > 0 else None
    return dict(F=F, I=I, P=P, Gp=Gp, H=H, carry=carry,
                net=net, nm=nm, drag=drag)


def first_carry(lo=1.0, hi=4.0, **kw):
    """성과보수가 처음 0보다 커지는 총배수(이분법)."""
    for _ in range(60):
        mid = (lo + hi) / 2
        if fees(m=mid, **kw)["carry"] > 0:
            hi = mid
        else:
            lo = mid
    return hi


def catchup_end(**kw):
    """캐치업이 끝나는 총배수: ca*prof = prof - H 인 지점."""
    base = fees(**kw)
    ca = kw.get("ca", 0.20)
    prof = base["H"] / (1 - ca)
    return (prof + kw.get("C", 100)) / base["I"]


def main():
    print("기본값: 약정 100, 10년, 관리보수 2%, 허들 8%, 성과보수 20%")
    print(f"허들 금액 {fees()['H']:.1f}, 투자금 {fees()['I']:.1f}")
    print()
    print(" 총배수  관리보수  성과보수  순수익   순배수  보수비중")
    for m in [1.5, 2.0, 2.5, 2.7, 2.8, 3.0, 3.06, 3.2, 3.5]:
        r = fees(m=m)
        print(f" {m:5.2f}x  {r['F']:7.1f}  {r['carry']:7.1f}  "
              f"{r['net']:6.1f}  {r['nm']:6.3f}x  {r['drag']:6.1%}")
    print()
    a, b = first_carry(), catchup_end()
    print(f"성과보수가 처음 생기는 총배수: {a:.3f}x")
    print(f"캐치업이 끝나는 총배수:       {b:.3f}x")
    print(f"그 사이 순배수(= 1 + 허들금액/약정): "
          f"{1 + fees()['H'] / 100:.3f}x")
    print()
    print("총배수 3배에서 허들과 캐치업을 바꾸면")
    for hu in [0.0, 0.06, 0.08, 0.10]:
        on = fees(m=3.0, hu=hu)["nm"]
        off = fees(m=3.0, hu=hu, cu=False)["nm"]
        print(f"  허들 {hu:4.0%}: 캐치업 켬 {on:.3f}x, 끔 {off:.3f}x")
    print()
    print("관리보수 2%를 '연 2%'로 읽느냐 '총 2%'로 읽느냐 (총배수 2배)")
    yr = fees(m=2.0)
    tot = fees(m=2.0, mf=0.002)
    print(f"  연 2% x 10년: 관리보수 {yr['F']:.1f}, 순배수 {yr['nm']:.3f}x")
    print(f"  총 2%(연 0.2%): 관리보수 {tot['F']:.1f}, "
          f"순배수 {tot['nm']:.3f}x")


if __name__ == "__main__":
    main()
