"""20장 (b): 사이트 함수로 R06 조합표와 R08 한 장 요약을 다시 낸다."""
import json
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch20/out/ 의 출력을 읽는다")
    sys.exit(2)

JS = r"""
const R=process.argv[1], A=R+"/site/assets", fs=require("fs"), vm=require("vm");
globalThis.window=globalThis; window.__LANG="ko";
globalThis.LGE=require(A+"/lg-engine.js");
for (const f of ["lg-model.js","lg-common.js"])
  vm.runInThisContext(fs.readFileSync(A+"/"+f,"utf8"));
const rd=n=>JSON.parse(fs.readFileSync(R+"/site/data/"+n+".json","utf8"));
const D={lg_life:rd("lg_life"), lg_cost:rd("lg_cost")}, v=LGM.profile();
const w=(t,c)=>LGC.mc(D,v,{rule:{trig:t,cut:c},trace:true});
const years=r=>{let hit=0,paths=0;r.trace.forEach(p=>{let n=0;
  for(let i=0;i<p.tr.length-1;i++) if(p.tr[i]<0.7*v.fa) n++;
  hit+=n; if(n) paths++;}); return [paths/r.paths, paths?hit/paths:0];};
const now=w(0.7,0.2), S=LGC.S(D,v), base=LGC.mc(D,v);
const off=o=>base.pRuin-LGC.mc(D,v,o).pRuin;
const fac=[["수명",off({fixedDeath:v.x+Math.round(LGE.expect(S))})],
  ["시장 변동",off({sigma:0})], ["의료비",off({med:()=>0})],
  ["간병",off({care:null})]];
const b=LGC.med(D,v), cum=[0], U=LGE.rng(21), pv=[];
for(let t=1;t<S.length;t++) cum.push(cum[t-1]+b(v.x+t,t)/Math.pow(1.02,t));
for(let i=0;i<4000;i++)
  pv.push(cum[Math.min(LGE.deathT(S,U())-1,cum.length-1)]);
pv.sort((a,c)=>a-c);
const cf=LGC.careFan(D,v,{paths:3000}), sus=LGE.sustain(
  LGC.mcp(D,v,{paths:1000}),0.9);
console.log(JSON.stringify({base:base.pRuin, now:now.pRuin, fac,
  solv:base.ok.find(z=>z.age===90).solvent, med:LGE.quantile(pv,0.9),
  grid:[0.5,0.7,0.9].map(t=>[t,[0.1,0.2,0.3].map(c=>w(t,c).pRuin)]),
  years:years(now), plan:LGE.planAge(S,v.x,0.1), sus:sus.spend/12,
  care:cf.reserve(0.9), spend:v.spend/12}));
"""
node = os.environ.get("NODE", "node")
run = subprocess.run([node, "-e", JS, str(Path(root))], capture_output=True,
                     text=True, encoding="utf-8", check=True)
d = json.loads(run.stdout)
print(f"규칙 없음 {d['base']:.1%}  규칙(70%, 20%) {d['now']:.1%}  "
      f"월 {d['spend'] * 0.2:.0f}만원 줄임")
print("소진 확률    줄임 10%  줄임 20%  줄임 30%")
for t, row in d["grid"]:
    print(f"  기준 {t:.0%}   " + "".join(f"{p:8.1%}  " for p in row))
share, mean = d["years"]
print(f"규칙이 한 번이라도 걸린 경로 {share:.1%}")
print(f"걸린 경로가 줄여 산 햇수 평균 {mean:.1f}년")
print("R08 한 장 요약(다시 계산한 값)")
print(f"  계획 나이 {d['plan']}세 / 소진 확률 {d['base']:.1%}")
print(f"  90세에 살아 있는 경로 중 자산이 남은 비율 {d['solv']:.0%}")
print("  요인을 끄면 줄어드는 폭: "
      + ", ".join(f"{n} {x * 100:.1f}" for n, x in d["fac"]) + " (%p)")
print(f"  성공 90% 월 지출 한도 {d['sus']:.0f}만원")
print(f"  간병비 준비금(90%) {d['care']:,.0f}만원")
print(f"  의료비 준비금(90%) {d['med']:,.0f}만원")
