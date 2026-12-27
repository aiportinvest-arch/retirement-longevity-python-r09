"""나라 판 처음 값을 읽어 같은 몬테카를로에 넣는다(node)."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = os.environ.get("AIPORT_ROOT")
if not ROOT:
    print("사이트 소스가 없으면 ch29/out/ 의 출력을 읽는다")
    sys.exit(2)
NODE = os.environ.get("NODE", "node")

JS = r"""
const A=process.argv[1], L=process.argv[2];
const fs=require("fs"), vm=require("vm");
globalThis.window=globalThis; window.__LANG=L;   // 나라 판은 언어로 정해진다
globalThis.LGE=require(A+"/assets/lg-engine.js");
const run=f=>vm.runInThisContext(fs.readFileSync(A+"/assets/"+f,"utf8"));
run("lg-model.js"); run("lg-common.js");
const D={};
for (const n of ["lg_life","lg_cost"])
  D[n]=JSON.parse(fs.readFileSync(A+"/data/"+n+".json","utf8"));
const sim=over=>{ const v=Object.assign({},LGM.profile(),over);
  return {v, ruin:Math.round(LGC.mc(D,v,{paths:2000}).pRuin*2000),
          med65:LGC.med(D,v)(65,0)}; };
const out={base:sim({})};
if (L==="en") {
  const kr=LGM.CC.ko.d, k=LGM.CC.en.d.fa/kr.fa;
  out.same=sim({spend:kr.spend*k, pension:kr.pension*k});
  out.at65=sim({s:65});
}
if (L==="ko") {
  let S, rows; globalThis.LGUI={mount:s=>{S=s}};
  run("screens/N05.js");
  const F={n:(x,d=2)=>x.toFixed(d)};
  out.k=S.calc({},{F,D,W:640,charts:{table:(h,r)=>{rows=r;return ""}}})
    .k.map(x=>x[0]+" "+x[1]);
  out.rows=rows;
}
console.log(JSON.stringify(out));
"""


def node(lang):
    r = subprocess.run([NODE, "-e", JS, str(Path(ROOT) / "site"), lang],
                       check=True, capture_output=True, text=True,
                       encoding="utf-8")
    return json.loads(r.stdout)


res = {cc: node(cc) for cc in ("ko", "en", "es")}
print("N05 요약:", " | ".join(res["ko"]["k"]))
for row in res["ko"]["rows"]:
    print(f"  {row[0]}: {row[4].split()[0]}")
print()
print("판     자산       연지출   월연금  개시  지출/자산  소진")
for cc, name in (("ko", "한국"), ("en", "미국"), ("es", "멕시코")):
    s = res[cc]["base"]
    v = s["v"]
    print(f"{name:4s} {v['fa']:>9,} {v['spend']:>8,} {v['pension']:>6,}"
          f"  {v['s']}  {v['spend'] / v['fa']:7.1%}  "
          f"{s['ruin'] / 2000:.2%}")
for key, label in (("same", "미국 판 + 한국 비율"),
                   ("at65", "미국 판 + 65세 개시")):
    s = res["en"][key]
    print(f"{label}: 지출 {s['v']['spend']:,.0f}, "
          f"연금 {s['v']['pension']:,.0f}, 소진 {s['ruin'] / 2000:.2%}")
print("65세 본인 의료비(연):",
      ", ".join(f"{n} {res[c]['base']['med65']:,.1f}" for c, n in
                (("ko", "한국"), ("en", "미국"), ("es", "멕시코"))))
