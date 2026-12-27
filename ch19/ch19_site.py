"""19장 (b): 사이트 함수를 node 로 불러 R05 화면 값을 다시 낸다."""
import json
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch19/out/ 의 출력을 읽는다")
    sys.exit(2)

JS = r"""
const R=process.argv[1], A=R+"/site/assets", fs=require("fs"), vm=require("vm");
globalThis.window=globalThis; window.__LANG="ko";
globalThis.LGE=require(A+"/lg-engine.js");
for (const f of ["lg-model.js","lg-common.js"])
  vm.runInThisContext(fs.readFileSync(A+"/"+f,"utf8"));
const rd=n=>JSON.parse(fs.readFileSync(R+"/site/data/"+n+".json","utf8"));
const D={lg_life:rd("lg_life"), lg_cost:rd("lg_cost")}, v=LGM.profile();
const couple=(xs,r,pr)=>LGC.mc(D,v,{spouse:{
  S:LGC.S(D,v,{x:xs,sex:"f"}), ratio:r, penRatio:pr}});
const one=LGC.mc(D,v), c=couple(62,0.67,0.7);
const med=a=>{const d=a.dep.filter(z=>z!==null).sort((p,q)=>p-q);
  return LGE.quantile(d,0.5);};
const long=LGC.S(D,v,{n:60});
const wide=(o)=>LGC.mc(D,v,Object.assign({S:long},o)).pRuin;
const young={S:LGC.S(D,v,{x:50,sex:"f"}), ratio:0.67, penRatio:0.7};
console.log(JSON.stringify({solo:one.pRuin, cp:c.pRuin,
  cut:[couple(50,0.67,0.7).pRuin, wide({spouse:young}), wide({}), young.S[45]],
  nocut:couple(62,1,1).pRuin, med:[med(one),med(c)],
  age:[50,55,62,70,75,80].map(x=>[x,couple(x,0.67,0.7).pRuin]),
  ratio:[0.5,0.6,0.67,0.8,0.9,1].map(r=>[r,couple(62,r,0.7).pRuin]),
  pen:[0.4,0.6,0.7,0.8,1].map(p=>[p,couple(62,0.67,p).pRuin])}));
"""
node = os.environ.get("NODE", "node")
run = subprocess.run([node, "-e", JS, str(Path(root))], capture_output=True,
                     text=True, encoding="utf-8", check=True)
d = json.loads(run.stdout)
print(f"나 혼자 {d['solo']:.1%}  부부 {d['cp']:.1%}  "
      f"안 줄면 {d['nocut']:.1%}")
print(f"낮아진 폭 {(d['nocut'] - d['cp']) * 100:.1f}%p")
print(f"바닥난 경로의 소진 나이 중앙: 혼자 {d['med'][0]:.0f}세, "
      f"부부 {d['med'][1]:.0f}세")
print("배우자 나이(여)  부부 소진   혼자와 차이")
for x, p in d["age"]:
    print(f"  {x}세            {p:6.1%}     {(p - d['solo']) * 100:+5.1f}%p")
print("지출 비율   부부 소진 (연금 70% 고정)")
for r, p in d["ratio"]:
    print(f"  {r:4.0%}      {p:6.1%}")
print("연금 비율   부부 소진 (지출 67% 고정)")
for r, p in d["pen"]:
    print(f"  {r:4.0%}      {p:6.1%}")
print(f"50세 배우자가 45년 뒤(95세)에도 살아 있을 확률 {d['cut'][3]:.1%}")
print("배우자 50세: 계산 기간을 내 110세까지 -> "
      f"{d['cut'][0]:.1%}")
print(f"  15년 더 늘리면 -> {d['cut'][1]:.1%} "
      f"(같은 조건의 혼자 {d['cut'][2]:.1%})")
