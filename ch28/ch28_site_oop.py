"""장기요양 시설 본인부담 자료를 읽고 N03·N04 화면과 맞춘다."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = os.environ.get("AIPORT_ROOT")
if not ROOT:
    print("사이트 소스가 없으면 ch28/out/ 의 출력을 읽는다")
    sys.exit(2)
NODE = os.environ.get("NODE", "node")
SITE = Path(ROOT) / "site"

JS = r"""
const A=process.argv[1], fs=require("fs"), vm=require("vm");
globalThis.window=globalThis; window.__LANG="ko";
globalThis.LGE=require(A+"/assets/lg-engine.js");
const run=f=>vm.runInThisContext(fs.readFileSync(A+"/assets/"+f,"utf8"));
run("lg-model.js"); run("lg-common.js");
const D={lg_cost:JSON.parse(
  fs.readFileSync(A+"/data/lg_cost.json","utf8"))};
let S; globalThis.LGUI={mount:s=>{S=s}};
let tables=[];
const F={n:(x,d=2)=>x.toFixed(d), pct:(x,d=1)=>(x*100).toFixed(d)+"%"};
const ctx={F,D,W:640,charts:{line:()=>"",
  table:(h,r)=>{tables.push(r);return ""}}};
const out={};
run("screens/N03.js");
const a=S.calc({},ctx); out.k3=a.k.map(x=>x[0]+" "+x[1]);
out.t3=tables[0];
tables=[];
run("screens/N04.js");
S.calc({},ctx); out.t4=tables[0];
console.log(JSON.stringify(out));
"""

r = subprocess.run([NODE, "-e", JS, str(SITE)], check=True,
                   capture_output=True, text=True, encoding="utf-8")
screen = json.loads(r.stdout)
cost = json.loads((SITE / "data" / "lg_cost.json").read_text("utf-8"))
oop = cost["ltc_ko"]["fac_oop"]

print("N03 요약:", " | ".join(screen["k3"]))
print("구분          2019   2022   2025  증가(19→25)")
for row, key in zip(screen["t3"], ["전체", "남성", "여성", "65~69세",
                                   "75~79세", "85~89세", "90세 이상"]):
    v = [oop[key][y] for y in ("2019", "2022", "2025")]
    assert [f"{x:.1f}" for x in v] == row[1:], key
    print(f"  {key:8s} {v[0]:6.1f} {v[1]:6.1f} {v[2]:6.1f}"
          f"   {v[2] / v[0] - 1:+.0%}")
print("자료 파일의 줄 가운데 화면에 없는 것:",
      ", ".join(k for k in oop if k not in (
          "전체", "남성", "여성", "65~69세", "75~79세", "85~89세",
          "90세 이상")) or "없음")

total = oop["전체"]
for pi in (0.02, 0.03):
    real = total["2025"] / (1 + pi) ** 6
    print(f"가상 물가 {pi:.0%}면 2025년 값은 2019년 돈으로 {real:.1f}만원"
          f" ({real / total['2019'] - 1:+.0%})")

print("N04 기준 요약 표(나라, 정상 나이, 가장 이른, 가장 늦은)")
for row in screen["t4"]:
    print("  " + " | ".join(str(c) for c in row))
