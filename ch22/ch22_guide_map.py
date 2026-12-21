"""22장: '사모란? 쉬운 시작' 화면이 무엇으로 만들어지는지 소스에서 읽는다.
입력: AIPORT_ROOT/app/pages.js, app/pcommon.js, i18n/{ko,en,es}.json."""
import json, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch22/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
js = (ROOT / "app" / "pages.js").read_text(encoding="utf-8")
pc = (ROOT / "app" / "pcommon.js").read_text(encoding="utf-8")
L = {g: json.loads((ROOT / "i18n" / f"{g}.json").read_text("utf-8"))
     for g in ("ko", "en", "es")}
ko = L["ko"]

# 1) 도구 탭 사이드바: MENUS.tools
tools = re.search(r"tools: (\{ calc: .*? \}) \};", pc).group(1)
menu = json.loads(re.sub(r"(\w+):", r'"\1":', tools))
print("1) 도구 탭 사이드바")
for g, pages in menu.items():
    print(f"  [{ko['menu.' + g]}] " + ", ".join(ko["page." + p] for p in pages))

# 2) guide() 본문만 잘라 읽는다
body = re.search(r"async function guide\(el\) \{(.*?)\n\}", js, re.S).group(1)
terms = json.loads(re.search(r"const terms = (\[.*?\]);", body).group(1))
steps = re.search(r"\[([\d, ]+)\]\.map\(i => `<li>\$\{t\(\"guide\.s\.",
                  body).group(1)
nstep = len(steps.split(","))
print(f"\n2) guide(): 단계 {nstep}개, 용어 {len(terms)}개, 유형 표는 TYPE_SETS")
print("  자료(D.) 사용:", body.count("D."), "곳 / href( 호출:",
      body.count("href("), "곳 / ready:", re.findall(r"ready\((.*?)\)", body))
need = re.search(r'SET === "tools" \? (\[.*?\])', js).group(1)
print("  그래도 main() 이 도구 탭에서 받는 자료:", need)

# 3) 화면이 쓰는 문구 키가 세 언어에 다 있는가
keys = (["page.guide", "guide.lead", "guide.c", "guide.dis"]
        + [f"guide.p{i}" for i in (1, 2, 3)]
        + [f"guide.s.{i}" for i in range(1, nstep + 1)]
        + [f"gl.{k}.{x}" for k in terms for x in ("t", "d")]
        + [f"ty.{k}" for k in json.loads(
            re.search(r"TYPE_SETS = (\[.*?\]);", pc).group(1))])
miss = {g: [k for k in keys if k not in d] for g, d in L.items()}
print(f"\n3) 문구 키 {len(keys)}개, 빠진 키:",
      {g: len(v) for g, v in miss.items()})
names = [ko[f"gl.{k}.t"] for k in terms]
print("  용어:", " · ".join(names[:6]))
print("       ", " · ".join(names[6:]))

# 4) 네 성향은 사이트에 있는가, 첫 화면 단추는 어디로 가는가
hits = [k for k, v in ko.items() if "성향" in v]
print(f"\n4) ko.json {len(ko):,}개 문구 가운데 '성향' 이 든 것: {len(hits)}개")
cta = re.findall(r'href\("(\w+)", "(\w+)"\)}">\$\{t\("(cover\.b\d)"\)', js)
for s, p, k in cta:
    print(f"  인트로 단추 '{ko[k]}' → {s}/{p}.html")
print("  도구 탭 아이콘이 여는 화면:",
      re.search(r'st === "tools" \? "(\w+)"', pc).group(1))

