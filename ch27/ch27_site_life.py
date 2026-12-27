"""생명표 자료로 N01 을 다시 계산하고 화면 표와 맞춘다."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = os.environ.get("AIPORT_ROOT")
if not ROOT:
    print("사이트 소스가 없으면 ch27/out/ 의 출력을 읽는다")
    sys.exit(2)
NODE = os.environ.get("NODE", "node")
SITE = Path(ROOT) / "site"

JS = r"""
const A=process.argv[1], fs=require("fs"), vm=require("vm");
globalThis.window=globalThis; window.__LANG="ko";
globalThis.LGE=require(A+"/assets/lg-engine.js");
const run=f=>vm.runInThisContext(fs.readFileSync(A+"/assets/"+f,"utf8"));
run("lg-model.js"); run("lg-common.js");
const D={lg_life:JSON.parse(
  fs.readFileSync(A+"/data/lg_life.json","utf8"))};
let S; globalThis.LGUI={mount:s=>{S=s}};
let rows;
const F={n:(x,d=2)=>x.toFixed(d)};
const ctx={F,D,W:640,
  charts:{cols:()=>"",table:(h,r)=>{rows=r;return ""}}};
run("screens/N01.js");
S.calc({},ctx);
console.log(JSON.stringify(rows));
"""

r = subprocess.run([NODE, "-e", JS, str(SITE)], check=True,
                   capture_output=True, text=True, encoding="utf-8")
screen = json.loads(r.stdout)
data = json.loads((SITE / "data" / "lg_life.json").read_text("utf-8"))


def expect(q, x):
    s, total = 1.0, 0.0
    for age in range(x, 110):
        s *= 1 - min(1.0, q[age] if age < len(q) else 1.0)
        total += s
    return total + 0.5


mine = {(c, s, x): expect(data["q"][c][s], x)
        for c in ("ko", "en", "es") for s in "mf" for x in (0, 65)}
names = [(c, s) for c in ("ko", "en", "es") for s in "mf"]
diff = 0
print("나라·성별   출생 시   65세   화면 표(출생, 65세)")
for (c, s), row in zip(names, screen):
    a, b = mine[(c, s, 0)], mine[(c, s, 65)]
    diff += (f"{a:.1f}", f"{b:.1f}") != (row[1], row[2])
    print(f"  {row[0]:6s} {a:8.1f} {b:6.1f}   ({row[1]}, {row[2]})")
print(f"화면 표와 다른 줄 {diff}개")

for x in (0, 65):
    avg = {c: (mine[(c, 'm', x)] + mine[(c, 'f', x)]) / 2
           for c in ("ko", "en", "es")}
    print(f"{x:2d}세 남녀 평균: 한국 {avg['ko']:.1f}, "
          f"미국 {avg['en']:.1f}, 멕시코 {avg['es']:.1f}")
    gap = mine[("ko", "f", x)] - mine[("es", "m", x)]
    print(f"     한국 여성 - 멕시코 남성 = {gap:.1f}년")

k = data["kosis"]
print("한국 남성의 (기대수명 - 건강수명)")
print(f"  통계청 정의(2024): "
      f"{mine[('ko', 'm', 0)] - k['hle']['m']['0']['2024']:.1f}년")
print(f"  WHO 정의(2023)  : "
      f"{mine[('ko', 'm', 0)] - k['hale']['0']['ko']['m']:.1f}년")
