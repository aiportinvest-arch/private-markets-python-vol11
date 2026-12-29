"""Chapter 12: port the Form D name classifier (formd_cls) of build_data.py,
run it on invented filing names, and see what changes when the order changes.
All filing names are synthetic."""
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
print("synthetic name → default order (sec→credit→real) / reversed (real→credit→sec)")
for nm, ty in NAMES:
    a = formd_cls(nm, ty)
    b = formd_cls(nm, ty, ("real", "credit", "sec"))
    mark = "  ← order matters" if a != b else ""
    print(f"{nm:<38} {a:>6} / {b:<6}{mark}")

# show which word matched
for nm in ("Cedar Strategic Partnerships III",
           "Elm Strategic Partners Co-Invest",
           "Spruce Creditor Recovery Fund"):
    m = SEC_RE.search(nm) or CRED_RE.search(nm)
    print(f"{nm}: matched = {m.group(0) if m else 'none'}")

# word boundary: credit is wrapped in \b, so Creditor is not caught
print("word boundary, Creditor vs Credit:",
      bool(CRED_RE.search("Creditor")), bool(CRED_RE.search("Credit")))
