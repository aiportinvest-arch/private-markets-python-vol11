"""Capítulo 13: recorta de pages.js las tres líneas de cálculo de fees,
las ejecuta con node y las compara con ch13_fees.py."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from ch13_fees import fees

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea las salidas en ch13/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "app" / "pages.js").read_text(encoding="utf-8")
lines = src.splitlines()

# líneas de cálculo dentro de fees (de const F = ... a const net = ...)
start = next(i for i, s in enumerate(lines)
             if s.startswith("async function fees("))
a = next(i for i in range(start, len(lines))
         if "const F = Math.min" in lines[i])
b = next(i for i in range(a, len(lines)) if "const net =" in lines[i])
body = "\n".join(s.strip() for s in lines[a:b + 1])
print(f"Recorte de pages.js, líneas {a + 1}-{b + 1} ({b - a + 1} líneas)")
print("Constantes:", sorted(set(re.findall(r"\b0\.\d+\b", body))))

if not shutil.which("node"):
    print("no hay node: se omite la comparación")
    sys.exit(0)

grid = [(m, hu, cu) for m in (1.5, 2.0, 2.7, 3.0, 3.5)
        for hu in (0.0, 0.08) for cu in (True, False)]
js = ("const g=%s; const out=[];\n"
      "for (const [m,hu,cu] of g) {\n"
      "const C=100,T=10,mf=0.02,ca=0.2;\n%s\n"
      "out.push([carry,nm,net]); }\n"
      "console.log(JSON.stringify(out));"
      % (json.dumps(grid), body))
res = subprocess.run(["node", "-e", js], capture_output=True,
                     text=True, check=True)
jsv = json.loads(res.stdout)

worst = 0.0
print()
print(" bruto hurdle c-up  |  neto node  | neto Python")
for (m, hu, cu), (carry, nm, net) in zip(grid, jsv):
    py = fees(m=m, hu=hu, cu=cu)
    worst = max(worst, abs(py["nm"] - nm), abs(py["carry"] - carry))
    print(f" {m:4.1f}x {hu:4.0%} {'sí' if cu else 'no':>3}  |"
          f"   {nm:7.4f}x  |   {py['nm']:7.4f}x")
print()
print(f"{len(grid)} combinaciones, mayor diferencia {worst:.2e}")

# comparación con valores de pantalla (Figuras 13-1, 13-3, 13-4)
screen = {(2.0, 0.08, True): 1.60, (3.0, 0.08, True): 2.16,
          (3.0, 0.08, False): 2.35}
for (m, hu, cu), shown in screen.items():
    v = fees(m=m, hu=hu, cu=cu)["nm"]
    ok = "coincide" if round(v, 2) == shown else "difiere"
    print(f"pantalla {shown:.2f}x  cálculo {v:.4f}x  -> {ok}")
