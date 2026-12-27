"""23장 (b): 사이트 함수로 A03·A04 화면 값을 다시 낸다."""
import json
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch23/out/ 의 출력을 읽는다")
    sys.exit(2)

JS = r"""
const R=process.argv[1], A=R+"/site/assets", fs=require("fs"), vm=require("vm");
globalThis.window=globalThis; window.__LANG="ko";
globalThis.LGE=require(A+"/lg-engine.js");
for (const f of ["lg-model.js","lg-common.js"])
  vm.runInThisContext(fs.readFileSync(A+"/"+f,"utf8"));
const rd=n=>JSON.parse(fs.readFileSync(R+"/site/data/"+n+".json","utf8"));
const D={lg_life:rd("lg_life"), lg_cost:rd("lg_cost")}, v=LGM.profile();
const S=LGC.S(D,v), fair=LGE.annuity(S,0.02), F0=v.fa*0.5;
const mid=r=>LGE.quantile(r.endB.map(b=>Math.max(0,b)).sort((a,b)=>a-b),0.5);
const self=(k,sg)=>LGE.mc({S,x:v.x,B0:F0,spend:F0/fair*k,pension:()=>0,
  med:()=>0,care:null,r:0.03,sigma:sg,paths:2000,seed:11});
const sw=self(1,0.11);
const a4=mk=>[0,0.2,0.4,0.6,0.8,1].map(f=>{const r=LGC.mc(D,v,
  {ann:f?{frac:f,price:fair*(1+mk)}:null}); return [f,r.pRuin,mid(r)];});
console.log(JSON.stringify({fair, inc:F0/fair, ruin:sw.pRuin, left:mid(sw),
  rate:[55,65,75,85].map(a=>[a,LGE.annuity(LGE.life(D.lg_life.q.ko.m,a),0.02)]),
  k:[0.6,0.7,0.8,0.9,1].map(k=>[k,self(k,0.11).pRuin]),
  sig:[0,0.05,0.11,0.17].map(s=>[s,self(1,s).pRuin]),
  a10:a4(0.1), mk:[0,0.1,0.2,0.3].map(m=>[m,a4(m)[1][1],a4(m)[2][1]])}));
"""
node = os.environ.get("NODE", "node")
run = subprocess.run([node, "-e", JS, str(Path(root))], capture_output=True,
                     text=True, encoding="utf-8", check=True)
d = json.loads(run.stdout)
print(f"공정가 {d['fair']:.2f}, 목돈 2.5억원의 연 연금 {d['inc']:.0f}만원")
n = round(d["ruin"] * 2000)
print(f"스스로 꺼내면 소진 {n}/2000 = {d['ruin']}, "
      f"남는 돈 중앙 {d['left']:,.0f}만원")
print(f"파이썬 서식 {d['ruin']:.1%} / 화면 서식(반올림 올림) "
      f"{int(n / 2 + 0.5) / 10:.1f}%")
print("나이별 공정가:", ", ".join(f"{a}세 {p:.2f}" for a, p in d["rate"]))
print("연금액의 몇 배를 꺼내나 -> 소진 확률")
print("  " + "  ".join(f"{k:.0%} {p:.1%}" for k, p in d["k"]))
print("변동성 -> 소진 확률(연금액만큼 꺼낼 때)")
print("  " + "  ".join(f"{s:.0%} {p:.1%}" for s, p in d["sig"]))
print("A04 (가산 10%)  비율  소진 확률  남는 돈 중앙값")
for f, p, m in d["a10"]:
    print(f"               {f:4.0%}   {p:6.1%}   {m / 10000:6.2f}억원")
print("가산별 소진 확률   20% 연금화  40% 연금화")
for m, p20, p40 in d["mk"]:
    print(f"  가산 {m:4.0%}          {p20:6.1%}     {p40:6.1%}")
