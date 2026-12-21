"""12장: build_data.py 의 Form D 이름 분류(formd_cls)를 옮겨
가상의 신고 이름에 돌리고, 검사 순서를 바꾸면 무엇이 달라지는지 본다.
신고 이름은 모두 지어낸 합성 자료다."""
import re

SEC_RE = re.compile(r"secondar|continuation|strategic partners", re.I)
CRED_RE = re.compile(r"\bcredit\b|lending|\bloans?\b|\bdebt\b|mezzanine"
                     r"|private debt|senior secured|\bBDC\b", re.I)
REAL_RE = re.compile(r"real estate|realty|\bproperty\b|properties"
                     r"|infrastructure|\breit\b|multifamily|apartment"
                     r"|housing|farmland|timber|\bhotel", re.I)
TYP = {"Private Equity Fund": "pe", "Venture Capital Fund": "vc",
       "Hedge Fund": "hf"}


def formd_cls(name, typ, order=("sec", "credit", "real")):
    rx = {"sec": SEC_RE, "credit": CRED_RE, "real": REAL_RE}
    for k in order:
        if rx[k].search(name):
            return k
    return TYP.get(typ, "unk")


NAMES = [
    ("Northwind Secondary Opportunities II", "Private Equity Fund"),
    ("Harbor Continuation Vehicle LP", "Private Equity Fund"),
    ("Ridge Real Estate Credit Fund", "Other Investment Fund"),
    ("Oak Infrastructure Secondaries", "Other Investment Fund"),
    ("Cedar Strategic Partnerships III", "Private Equity Fund"),
    ("Elm Strategic Partners Co-Invest", "Venture Capital Fund"),
    ("Pine GP-Led Fund I", "Private Equity Fund"),
    ("Aspen LP Interest Fund", "Private Equity Fund"),
    ("Maple Ventures III", "Venture Capital Fund"),
    ("Birch Holdings LP", "Other Investment Fund"),
    ("Spruce Creditor Recovery Fund", "Hedge Fund"),
]
print("합성 신고 이름 → 기본 순서(sec→credit→real) / 바꾼 순서(real→credit→sec)")
for nm, ty in NAMES:
    a = formd_cls(nm, ty)
    b = formd_cls(nm, ty, ("real", "credit", "sec"))
    mark = "  ← 순서에 따라 달라짐" if a != b else ""
    print(f"{nm:<38} {a:>6} / {b:<6}{mark}")

# 어떤 말에 걸렸는지 보여 주기
for nm in ("Cedar Strategic Partnerships III",
           "Elm Strategic Partners Co-Invest",
           "Spruce Creditor Recovery Fund"):
    m = SEC_RE.search(nm) or CRED_RE.search(nm)
    print(f"{nm}: 걸린 말 = {m.group(0) if m else '없음'}")

# 단어 경계: credit 은 \b 로 묶여 Creditor 를 잡지 않는다
print("Creditor 와 credit 단어 경계:",
      bool(CRED_RE.search("Creditor")), bool(CRED_RE.search("Credit")))
