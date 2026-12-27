"""사이트 몬테카를로로 16개 조합을 돌려 R03 값과 맞춘다."""
import itertools, json, math, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("사이트 소스가 없으면 ch17/out/ 의 출력을 읽는다")
    sys.exit(2)
SITE = Path(os.environ["AIPORT_ROOT"]) / "site"
JS = """globalThis.window=globalThis; window.__LANG="ko";
const A=process.argv[1], fs=require("fs"), vm=require("vm");
const run=f=>vm.runInThisContext(fs.readFileSync(A+"/assets/"+f,"utf8"));
globalThis.LGE=require(A+"/assets/lg-engine.js");
run("lg-model.js"); run("lg-common.js");
const read=n=>JSON.parse(fs.readFileSync(A+"/data/"+n+".json"));
const D={lg_life:read("lg_life"), lg_cost:read("lg_cost")};
const v=LGM.profile(), e=Math.round(LGE.expect(LGC.S(D,v)));
const off=[{fixedDeath:v.x+e},{sigma:0},{med:()=>0},{care:null}];
const p=[];
for(let m=0;m<16;m++)
  p.push(LGC.mc(D,v,Object.assign({paths:2000},
    ...off.filter((o,k)=>m>>k&1))).pRuin);
console.log(JSON.stringify({e, age:v.x+e, p}));"""
js = json.loads(subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(SITE)],
    check=True, capture_output=True, encoding="utf-8").stdout)
p = js["p"]  # p[m]: m 의 비트 k 가 켜지면 요인 k 를 끈 값
names = ("수명", "시장", "의료비", "간병")
base = p[0]
print(f"기대여명 반올림 {js['e']}년 -> 사망 {js['age']}세 고정")
print(f"기본 소진 확률 {base:.1%}")
print("요인    끈 확률  하나만 끔   샤플리")
for k, name in enumerate(names):
    bit = 1 << k
    one = base - p[bit]
    sh = 0.0
    for m in range(16):
        if not m & bit:
            n = bin(m).count("1")
            w = math.factorial(n) * math.factorial(3 - n) / 24
            sh += w * (p[m] - p[m | bit])
    print(f"{name:<5}{p[bit]:8.1%}{one * 100:9.1f}{sh * 100:9.1f}  %p")
print(f"하나만 끄기의 합 {sum(base - p[1 << k] for k in range(4)) * 100:.1f}%p")
print(f"샤플리의 합 = 기본 - 모두 끔 = {(base - p[15]) * 100:.1f}%p")
print("\n둘을 같이 끔      소진 확률  겹침(%p)")
for a, b in itertools.combinations(range(4), 2):
    both = p[1 << a | 1 << b]
    over = (base - p[1 << a]) + (base - p[1 << b]) - (base - both)
    print(f"{names[a]}+{names[b]:<8}{both:8.1%}{over * 100:10.1f}")
