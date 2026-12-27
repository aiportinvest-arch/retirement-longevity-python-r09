"""H01·H02 화면의 계산을 node 로 불러 파이썬 값과 맞춘다."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = os.environ.get("AIPORT_ROOT")
if not ROOT:
    print("사이트 소스가 없으면 ch25/out/ 의 출력을 읽는다")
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
const F={n:(x,d=2)=>x.toFixed(d), pct:(x,d=1)=>(x*100).toFixed(d)+"%",
         money:LGM.money};
const ctx={F,D,W:640,hbars:()=>"",
  charts:{bars:()=>"",table:()=>""}};
const defaults=()=>{
  const v=Object.assign({},LGM.profile(),
                        {spendM:LGM.profile().spend/12});
  (S.shared||[]).map(LGM.shared).concat(S.inputs(D,{}))
    .forEach(d=>{ if(d.id) v[d.id]=d.value; });
  return v; };
const out={};
run("screens/H01.js");
out.h01=S.calc(defaults(),ctx).k.map(x=>x.join(" = "));
run("screens/H02.js");
const v=defaults();
out.h02=S.calc(v,ctx).k.map(x=>x.join(" = "));
const rev=LGC.mc(D,v,{paths:2000,
  pension:a=>LGC.pen(v)(a)+(a>v.x?v.hv*v.dr/100:0)});
out.rev={x:v.x, death:rev.death, endB:rev.endB};
console.log(JSON.stringify(out));
"""


def node(code):
    site = Path(ROOT) / "site"
    r = subprocess.run([NODE, "-e", code, str(site)], check=True,
                       capture_output=True, text=True, encoding="utf-8")
    return json.loads(r.stdout)


o = node(JS)
for name in ("h01", "h02"):
    print(name.upper(), "화면 요약 칸")
    for line in o[name]:
        print("  " + line)

rev, hv = o["rev"], 40000
net, full, over = [], [], 0
for age, end in zip(rev["death"], rev["endB"]):
    t = age - rev["x"]
    loan = 1600 * (1.04 ** t - 1) / 0.04      # 이자 4%는 가정
    over += loan > hv
    net.append(max(0.0, end) + max(0.0, hv - loan))
    full.append(max(0.0, end) + hv - loan)


def median(xs):
    xs = sorted(xs)
    return (xs[len(xs) // 2 - 1] + xs[len(xs) // 2]) / 2


print("담보 연금에 대출 이자 4%를 얹어 다시 세면")
print(f"  사망 때 대출이 집값을 넘는 경로 {over}/{len(net)}"
      f" = {over / len(net):.1%}")
print("  남는 재산 중앙값(금융+집값-대출)")
print(f"    넘는 빚은 갚지 않음: {median(net) / 10000:.2f}억원")
print(f"    넘는 빚까지 갚음  : {median(full) / 10000:.2f}억원")
