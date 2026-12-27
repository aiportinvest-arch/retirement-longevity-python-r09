"""R01 의 네 숫자를 파이썬으로 다시 계산해 화면 함수와 맞춘다."""
import json, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("사이트 소스가 없으면 ch15/out/ 의 출력을 읽는다")
    sys.exit(2)
SITE = Path(os.environ["AIPORT_ROOT"]) / "site"
JS = """globalThis.window=globalThis; window.__LANG="ko";
const A=process.argv[1], fs=require("fs"), vm=require("vm");
const run=f=>vm.runInThisContext(fs.readFileSync(A+"/assets/"+f,"utf8"));
globalThis.LGE=require(A+"/assets/lg-engine.js");
run("lg-model.js"); run("lg-common.js");
const D={lg_cost:JSON.parse(fs.readFileSync(A+"/data/lg_cost.json"))};
let S; globalThis.LGUI={mount:s=>{if(s.id==="R01")S=s}};
run("screens/R01.js");
const v=LGM.profile(), med=LGC.med(D,v);
const F={money:x=>LGM.money(x), n:(x,d=2)=>x.toFixed(d)};
const none=()=>"", r=S.calc(Object.assign({},v),
  {F,D,W:760,i:0,charts:{line:none,table:none}});
console.log(JSON.stringify({v, k:r.k.map(x=>x[1]),
  med:Array.from({length:46},(_,t)=>med(v.x+t,t))}));"""
js = json.loads(subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(SITE)],
    check=True, capture_output=True, encoding="utf-8").stdout)
v, med = js["v"], js["med"]
x, r, n = v["x"], v["mu"] / 100, 110 - v["x"]

def W(spend, t):
    pension = 12 * v["pension"] if x + t > v["s"] else 0
    return spend - pension + med[t]

def path(rate, spend):
    p = [v["fa"]]
    for t in range(1, n + 1):
        p.append(p[-1] * (1 + rate) - W(spend, t))
    return p

def dep(p):
    for t in range(1, len(p)):
        if p[t] < 0:
            return x + t - 1 + p[t - 1] / (p[t - 1] - p[t])

lo, hi = 0.0, v["fa"] + 12 * v["pension"] + 1
for _ in range(40):
    m = (lo + hi) / 2
    ok = all(b >= 0 for b in path(r, m)[: 100 - x + 1])
    lo, hi = (m, hi) if ok else (lo, m)
pv = need = 0.0
for t in range(1, 100 - x + 1):
    pv += W(v["spend"], t) / (1 + r) ** t
    need = max(need, pv)
d0, d1 = dep(path(r, v["spend"])), dep(path(r - 0.02, v["spend"]))
for t in (1, 2, 3, 35):
    p = path(r, v["spend"])
    print(f"{x + t:3d}세  의료비 {med[t]:6.1f}  인출 {W(v['spend'], t):7.1f}"
          f"  잔액 {p[t]:9,.1f}")
print(f"소진(3%) {d0}   소진(1%) {d1:.2f}세")
print(f"최대 월 지출 {lo / 12:.2f}  필요 자산 {need:,.1f} (만원)")
print("화면:", " / ".join(js["k"]))
assert d0 is None and int(d1) == 100 and round(lo / 12) == 304
