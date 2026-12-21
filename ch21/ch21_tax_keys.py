"""21장: tax 화면이 부르는 문구 키를 pages.js 에서 읽고,
세 언어 문구 파일(ko·en·es)에 모두 있는지, 숫자가 섞였는지 확인한다."""
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch21/out/ 의 출력 파일을 읽으면 된다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
lines = (ROOT / "app/pages.js").read_text(encoding="utf-8").splitlines()
st = next(i for i, s in enumerate(lines) if s.startswith("async function tax("))
body = "\n".join(lines[st:st + 9])
items = re.findall(r'"(\w+)"', re.search(r"\[([^\]]*)\]\.map", body)[1])
print(f"tax 함수 {st + 1}줄, 항목 {len(items)}개:")
print(" ", " ".join(items))

build = (ROOT / "build.py").read_text(encoding="utf-8")
sets = re.findall(r'"(\w+)"', re.search(r"TYPE_SETS = \[([^\]]*)\]", build)[1])
tools = re.search(r"TOOL_PAGES = \[([^\]]*)\]", build)[1]
print("유형 탭:", " ".join(sets), "/ 도구 탭에 tax 있음:", '"tax"' in tools)

keys = [f"tax.{k}.{c}" for k in items for c in "tda"]
keys += [f"tax.chk.{i}" for i in range(1, 6)]
keys += [f"tax.c.{s}" for s in sets]
keys += ["tax.t", "tax.what", "tax.ask", "tax.n", "tax.chk", "tax.link"]
print("화면이 부르는 키", len(keys), "개")

L = {}
for lang in ("ko", "en", "es"):
    L[lang] = json.loads((ROOT / f"i18n/{lang}.json").read_text(
        encoding="utf-8"))
    miss = [k for k in keys if k not in L[lang]]
    print(f"  {lang}: 없는 키 {len(miss)}개 {miss[:3]}")
print("  빈 탭 키 'tax.c.' 있음:", "tax.c." in L["ko"])

ko = L["ko"]
print("\n항목 이름(화면 표의 첫 열)")
for k in items:
    print(f"  {k:8} {ko[f'tax.{k}.t']}")

dig = [k for k in keys if re.search(r"\d", ko[k].replace("K-1", ""))]
print("\nK-1 말고 숫자가 들어간 문구:", dig or "없음")
n_d = sum(len(ko[f"tax.{k}.d"]) for k in items)
n_a = sum(len(ko[f"tax.{k}.a"]) for k in items)
print(f"설명 열 평균 {n_d / len(items):.0f}자, 질문 열 평균 "
      f"{n_a / len(items):.0f}자")
print("질문 열이 물음표로 끝남:",
      sum(ko[f"tax.{k}.a"].endswith("?") for k in items), "/", len(items))
