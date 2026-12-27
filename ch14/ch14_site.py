"""C06·C07 의 값을 파이썬으로 다시 계산해 화면 함수와 맞춘다."""
import json, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("사이트 소스가 없으면 ch14/out/ 의 출력을 읽는다")
    sys.exit(2)
SITE = Path(os.environ["AIPORT_ROOT"]) / "site"
JS = """globalThis.window=globalThis; window.__LANG="ko";
const A=process.argv[1], fs=require("fs"), vm=require("vm");
const run=f=>vm.runInThisContext(fs.readFileSync(A+"/assets/"+f,"utf8"));
globalThis.LGE=require(A+"/assets/lg-engine.js");
run("lg-model.js"); run("lg-common.js");
const D={lg_life:JSON.parse(fs.readFileSync(A+"/data/lg_life.json"))};
const v=LGM.profile(), out={};
const F={money:x=>LGM.money(x), pct:(x,d=1)=>(x*100).toFixed(d)+"%"};
const none=()=>"";
for (const id of ["C06","C07"]) {
  let S; globalThis.LGUI={mount:s=>{S=s}}; run("screens/"+id+".js");
  const w=Object.assign({},v);
  S.inputs().forEach(d=>{w[d.id]=d.value});
  const r=S.calc(w,{F,D,W:760,charts:{cols:none,bars:none,table:none}});
  out[id]=r.k.map(x=>x[1]);
  Object.assign(out, {in:Object.assign(out.in||{}, w)});
}
out.q=D.lg_life.q.ko.f;
out.pv=LGC.careFan(D,v,{share:1}).pv;
out.male=LGC.S(D,v);
console.log(JSON.stringify(out));"""
js = json.loads(subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(SITE)],
    check=True, capture_output=True, encoding="utf-8").stdout)
v, r = js["in"], 0.02

def money(x):
    return f"{x / 10000:,.2f}억원" if x >= 10000 else f"{x:,.0f}만원"

S = [1.0]  # 돌보는 사람(여성) 생존
for t in range(60):
    S.append(S[-1] * (1 - min(1, js["q"][v["ca"] + t])))
t0 = max(0, v["careStart"] - v["x"])
loss = sum(v["w"] * v["red"] / 100 * (1 + v["g"] / 100) ** t * S[t]
           / (1 + r) ** t for t in range(t0 + 1, t0 + v["dur"] + 1))
pen = loss * v["pr"] / 100
c06 = [money(loss), money(pen), money(loss + pen)]
print("C06 파이썬", *c06)
print("C06 화면  ", *js["C06"][:3])
assert c06 == js["C06"][:3]

pp = sum(v["prem"] * js["male"][t] / (1 + r) ** t
         for t in range(1, 80 - v["x"] + 1))
pv = js["pv"]
ins = [0.4 * s + pp for s in pv]
fam = [0.5 * s + 0.5 * s * v["fv"] / 100 for s in pv]
means = [money(sum(a) / len(a)) for a in (pv, ins, fam)]
cheaper = sum(a < b - 1e-9 for a, b in zip(ins, pv)) / len(pv)
print(f"\n보험료 현재가치 {pp:,.1f}만원")
print("C07 파이썬", *means, f"{cheaper:.0%}")
print("C07 화면  ", *js["C07"])
assert means + [f"{cheaper:.0%}"] == js["C07"]
print(f"보험이 싸지는 비용 문턱 {pp / 0.6:,.0f}만원")
