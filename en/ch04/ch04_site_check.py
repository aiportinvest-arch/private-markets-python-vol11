"""Chapter 4: read the example constant and xirr from the site source, run them
with node, and match them against the Python port (ch04_metrics.py)."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch04_metrics import cf_calc  # noqa: E402

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch04/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
pages = (ROOT / "app/pages.js").read_text(encoding="utf-8").splitlines()
common = (ROOT / "app/pcommon.js").read_text(encoding="utf-8").splitlines()


def block(lines, head):          # from the line starting with head to "}"
    i = next(k for k, s in enumerate(lines) if s.startswith(head))
    if lines[i].rstrip().endswith(";"):
        return i + 1, lines[i]
    j = next(k for k in range(i, len(lines)) if lines[k] == "}")
    return i + 1, "\n".join(lines[i:j + 1])


parts = {}
for name, src, head in [("EXAMPLE", pages, "const EXAMPLE"),
                        ("tms", pages, "const tms"),
                        ("cfCalc", pages, "function cfCalc"),
                        ("xirr", common, "export function xirr")]:
    no, code = block(src, head)
    parts[name] = code.replace("export ", "", 1)
    print(f"{name:<8} found at line {no}")

ex = parts["EXAMPLE"]
rows = [(d, int(v)) for d, v in
        re.findall(r'\["(\d{4}-\d\d-\d\d)", (-?\d+)\]', ex)]
nav = int(re.search(r"nav: (\d+)", ex).group(1))
nav_date = re.search(r'navDate: "([\d-]+)"', ex).group(1)
print("example rows", len(rows), "value", nav, "date", nav_date)

js = "\n".join(parts[k] for k in ("xirr", "EXAMPLE", "tms", "cfCalc"))
js += """
const out = [600, 700, 800].map(n => {
  const r = cfCalc({ ...EXAMPLE, nav: n });
  return { nav: n, tvpi: r.tvpi, irr: r.irr };
});
console.log(JSON.stringify(out));"""
node = shutil.which("node")
js_res = None
if node:
    p = subprocess.run([node, "-e", js], capture_output=True, text=True)
    if p.returncode == 0:
        js_res = {d["nav"]: d for d in json.loads(p.stdout)}
    else:
        print("node failed:", p.stderr.strip()[:200])
else:
    print("node not found: printing Python values only")

print("value  TVPI(py)  IRR(py)     IRR(js)     diff")
for n in (600, 700, 800):
    r = cf_calc(rows, n, nav_date)
    line = f"{n:5d}  {r['tvpi']:.4f}  {r['irr'] * 100:9.6f}%"
    if js_res:
        j = js_res[n]["irr"]
        line += f"  {j * 100:9.6f}%  {abs(j - r['irr']):.1e}"
    print(line)
    print(f"       on screen: TVPI {r['tvpi']:.2f}x  IRR {r['irr'] * 100:.1f}%")
