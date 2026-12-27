"""H03 의 선택지 순위를 node 로 불러 경로 수와 크기 변화를 본다."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = os.environ.get("AIPORT_ROOT")
if not ROOT:
    print("사이트 소스가 없으면 ch26/out/ 의 출력을 읽는다")
    sys.exit(2)
NODE = os.environ.get("NODE", "node")

JS = r"""
const A=process.argv[1], fs=require("fs"), vm=require("vm");
globalThis.window=globalThis; window.__LANG="ko";
globalThis.LGE=require(A+"/assets/lg-engine.js");
const run=f=>vm.runInThisContext(fs.readFileSync(A+"/assets/"+f,"utf8"));
run("lg-model.js"); run("lg-common.js");
const D={};
for (const n of ["lg_life","lg_cost"])
  D[n]=JSON.parse(fs.readFileSync(A+"/data/"+n+".json","utf8"));
let S; globalThis.LGUI={mount:s=>{S=s}};
let rows;
const F={n:(x,d=2)=>x.toFixed(d), pct:(x,d=1)=>(x*100).toFixed(d)+"%",
         money:LGM.money};
const ctx={F,D,W:640,hbars:()=>"",
  charts:{table:(h,r)=>{rows=r;return ""}}};
run("screens/H03.js");
const calc=over=>{
  const v=Object.assign({},LGM.profile(),
                        {spendM:LGM.profile().spend/12});
  S.shared.map(LGM.shared).concat(S.inputs(D,{}))
    .forEach(d=>{ if(d.id) v[d.id]=d.value; });
  Object.assign(v,over);
  const k=S.calc(v,ctx).k; return {base:k[3][1], rows}; };
const out={now:calc({})};
out.sweep=[10,20,30,40,50].map(z=>({z, rows:calc({z6:z}).rows}));
const rule={type:"lin",normal:65,early:0.06,delay:0.072};
out.fac=LGE.claimFactor(68,rule)/LGE.claimFactor(65,rule);
const P=LGM.profile(), o={paths:2000};
const n=x=>Math.round(LGC.mc(D,P,Object.assign({},o,x)).pRuin*2000);
const price=LGE.annuity(LGC.S(D,P),P.r/100)*1.1;
out.count=[["기본",n({})],
  ["조절 규칙",n({rule:{trig:0.7,cut:0.2}})],
  ["30% 연금화",n({ann:{frac:0.3,price}})],
  ["지출 10%",n({spend:P.spend*0.9})]];
console.log(JSON.stringify(out));
"""

r = subprocess.run([NODE, "-e", JS, str(Path(ROOT) / "site")],
                   check=True, capture_output=True, text=True,
                   encoding="utf-8")
o = json.loads(r.stdout)
now = o["now"]
print(f"기본 소진 확률 {now['base']}  (2,000경로)")
for rank, name, cut, p, screen in now["rows"]:
    print(f"{rank}. {name}")
    print(f"     폭 {cut}, 바뀐 확률 {p} (자세히: {screen})")
print("소진 경로 수: " + ", ".join(f"{a} {b}" for a, b in o["count"]))
print(f"연금 3년 늦추기 배수 68세/65세 = {o['fac']:.3f}")

print("연금화 비율을 바꾸면 '연금화' 줄의 순위와 폭")
for s in o["sweep"]:
    for rank, name, cut, *_ in s["rows"]:
        if name.endswith("연금화"):
            print(f"  {s['z']:2d}% : {rank}위, {cut}")
    top = s["rows"][0]
    print(f"        1위 {top[1][:16]} {top[2]}")
