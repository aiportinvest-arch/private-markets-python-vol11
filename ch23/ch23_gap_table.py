"""23장: 여섯 탭의 빈칸 현황표를 화면이 쓰는 문구 파일(i18n/*.json)에서 다시 세고,
공통 줄이 지금 화면 구성과 맞는지 pages.js 와 대조한다.
입력: AIPORT_ROOT/app/pages.js, app/pcommon.js, i18n/{ko,en,es}.json."""
import json, os, re, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch23/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
js = (ROOT / "app" / "pages.js").read_text(encoding="utf-8")
pc = (ROOT / "app" / "pcommon.js").read_text(encoding="utf-8")
L = {g: json.loads((ROOT / "i18n" / f"{g}.json").read_text("utf-8"))
     for g in ("ko", "en", "es")}
ko = L["ko"]
GAPN = int(re.search(r"const GAPN = (\d+);", js).group(1))
SETS = json.loads(re.search(r"TYPE_SETS = (\[.*?\]);", pc).group(1))
ST = ["blank", "proxy", "derived", "none"]


def rows(s):                       # pages.js gaps() 와 같은 순서로 8줄을 만든다
    own = [f"gap.{s}.{i}" for i in range(1, GAPN + 1)]
    return own + [f"gap.all.{i}" for i in (1, 2, 3)]


print(f"1) GAPN = {GAPN}, 탭 {len(SETS)}개 → 탭마다 {GAPN} + 공통 3 줄")
tot, own_tot = Counter(), Counter()
print("  탭       " + "  ".join(f"{ko['gst.' + s]:>4s}" for s in ST) + "  합")
for s in SETS:
    c = Counter(ko[k + ".s"] for k in rows(s))
    tot += c
    own_tot += Counter(ko[k + ".s"] for k in rows(s)[:GAPN])
    print(f"  {s:7s} " + "  ".join(f"{c[x]:>5d}" for x in ST)
          + f"  {sum(c.values()):>3d}")
print("  합계    " + "  ".join(f"{tot[x]:>5d}" for x in ST)
      + f"  {sum(tot.values()):>3d}")
print("  공통 3줄을 뺀 유형 고유 줄:", dict(own_tot), "=", sum(own_tot.values()))

extra = [k for k in ko if re.fullmatch(rf"gap\.\w+\.{GAPN + 1}\.i", k)]
print(f"  {GAPN + 1}번째 줄 키가 있는 탭: {extra or '없음'} (GAPN 과 문구 수 일치)")

# 2) 상태 값은 세 언어가 같은가(화면은 이 값을 다시 gst. 로 번역한다)
diff = [k for s in SETS for k in rows(s)
        if len({L[g][k + '.s'] for g in L}) > 1]
print("\n2) 세 언어에서 상태 값이 다른 줄:", diff or "없음")

# 3) 공통 줄의 문구와 지금 화면 구성 대조
print("\n3) 공통 줄")
for i in (1, 2, 3):
    k = f"gap.all.{i}"
    print(f"  {i}. {ko[k + '.i']} [{ko['gst.' + ko[k + '.s']]}]"
          f" {ko[k + '.w'][:40]}…")
merge = re.search(r"export const MERGE = (\{.*?\});", pc).group(1)
merge = json.loads(re.sub(r"(\w+):", r'"\1":', merge))
hub = [n for n, a in merge.items() if "fxhedge" in a]
print("  환헤지 보기 fxhedge 가 든 묶음 화면:", hub,
      "/ 함수 정의:", "async function fxhedge(" in js)
print(f"  보기 이름: '{ko['page.fxhedge']}', 묶음 화면 이름: '{ko['page.ratehub']}'")
tools = re.search(r"tools: \{ (calc: .*?) \}", pc).group(1)
print("  도구 탭 화면:", re.findall(r'"(\w+)"', tools))

# 4) 사유 칸을 낱말로 묶어 본다(손으로 다시 확인할 1차 분류)
KEY = [("유료·회원", ("유료", "회원")),
       ("수집 안 함", ("수집 대상", "수집하지", "수집본", "정형화", "반영하지",
                   "깨져", "찾지 못")),
       ("표본·단위", ("표본", "단위", "등록된 조합만", "개뿐", "적어")),
       ("구분 없음", ("구분이 없", "구분하지 않", "유형이 없", "통계가 없",
                   "없습니다"))]
print("\n4) 유형 고유 30줄의 사유 낱말(먼저 걸리는 묶음 하나로)")
grp = {}
for s in SETS:
    for i, k in enumerate(rows(s)[:GAPN], 1):
        w = ko[k + ".w"]
        g = "만들지 않음" if ko[k + ".s"] == "none" else next(
            (n for n, ws in KEY if any(x in w for x in ws)), "기타")
        grp.setdefault(g, []).append(f"{s}{i}")
for g, ks in grp.items():
    print(f"  {g:6s} {len(ks):>2d}줄: {' '.join(ks)}")
