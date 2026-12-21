"""12장: 사이트 자료 formd.json 으로 세컨더리 추정 신고를 다시 센다.
분기 건수·누적·재생 화면의 순위, 상위 20건이 어떤 말에 걸렸는지 본다."""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch12/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
FD = json.loads((ROOT / "data/formd.json").read_text(encoding="utf-8"))
Q, C = FD["quarters"], FD["cls"]
ALL = ["pe", "vc", "hf", "credit", "real", "sec"]

sec = C["sec"]["n"]
print("기준", FD["asof"], "분기", Q[0], "~", Q[-1], len(Q), "개")
print("세컨더리 추정 신고: 최근", sec[-1], "건, 누적", sum(sec), "건")
for i, q in enumerate(Q):
    v = [C[k]["n"][i] for k in ALL]
    rank = 1 + sum(x > C["sec"]["n"][i] for x in v)
    print(f"{q} {sec[i]:>3}건 판매액 {C['sec']['sold'][i]:5.2f}B"
          f" 여섯 유형 중 {rank}위")
tot = {k: sum(C[k]["n"]) for k in ALL + ["unk"]}
print("유형별 누적:", ", ".join(f"{k} {v}" for k, v in tot.items()))
raw = Counter()
for d in FD["raw_types_n"].values():
    raw.update(d)
print("SEC 펀드 구분(원래 칸) 누적:")
for k, v in raw.most_common():
    print(f"  {k:<22} {v:>6}")
print("합계: SEC 유형", sum(raw.values()), "/ 사이트 분류", sum(tot.values()))

# 상위 20건(최근 4분기, 판매액 순)이 어느 말에 걸렸나
pat = re.compile(r"secondar|continuation|strategic partners", re.I)
hit = Counter()
for r in FD["top"]["sec"]:
    w = pat.search(r["name"]).group(0).lower()
    hit[w] += 1
print("상위", len(FD["top"]["sec"]), "건이 걸린 말:", dict(hit))
print("'strategic partners' 로만 걸린 신고(이름, 분기, 판매액 백만 달러):")
for r in FD["top"]["sec"]:
    if not re.search(r"secondar|continuation", r["name"], re.I):
        print(f"  {r['name'][:44]:<44} {r['q']} {r['sold'] / 1e6:>5,.0f}M")
s20 = sum(r["sold"] for r in FD["top"]["sec"]) / 1e9
s4 = sum(C["sec"]["sold"][-4:])
print(f"상위 20건 판매액 {s20:.2f}B / 최근 4분기 합계 {s4:.2f}B")
big = FD["top"]["sec"][0]
print(f"1위 {big['name']}: {big['sold'] / 1e9:.2f}B, 투자자 {big['inv']:.0f}명")
