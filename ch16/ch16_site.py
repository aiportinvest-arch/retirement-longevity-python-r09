"""사이트 몬테카를로의 결과를 받아 파이썬으로 다시 집계한다."""
import json, math, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("사이트 소스가 없으면 ch16/out/ 의 출력을 읽는다")
    sys.exit(2)
SITE = Path(os.environ["AIPORT_ROOT"]) / "site"
JS = """globalThis.window=globalThis; window.__LANG="ko";
const A=process.argv[1], fs=require("fs"), vm=require("vm");
const run=f=>vm.runInThisContext(fs.readFileSync(A+"/assets/"+f,"utf8"));
globalThis.LGE=require(A+"/assets/lg-engine.js");
run("lg-model.js"); run("lg-common.js");
const read=n=>JSON.parse(fs.readFileSync(A+"/data/"+n+".json"));
const D={lg_life:read("lg_life"), lg_cost:read("lg_cost")};
const v=LGM.profile(), r=LGC.mc(D,v,{trace:true});
console.log(JSON.stringify({p:r.pRuin, dep:r.dep, tr:r.trace.map(
  t=>[t.T-v.x, t.d, t.care, t.ret10])}));"""
js = json.loads(subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(SITE)],
    check=True, capture_output=True, encoding="utf-8").stdout)
tr = js["tr"]
ruined = [t for t in tr if t[1] is not None]
ages = sorted(d for d in js["dep"] if d is not None)
n = len(ages)
median = (ages[(n - 1) // 2] + ages[n // 2]) / 2
print(f"경로 {len(tr):,}  소진 {n}  확률 {n / len(tr):.1%}"
      f"  중앙 나이 {median:.0f}세")
assert abs(n / len(tr) - js["p"]) < 1e-12

print("나이 구간   전체 경로 중 비율")
for lo in range(75, 100, 5):
    share = sum(lo <= a < lo + 5 for a in ages) / len(tr)
    print(f"{lo}~{lo + 4}세  {share:6.2%}")

def mean(rows, k):
    return sum(row[k] for row in rows) / len(rows)

print("\n항목            소진 경로    전체")
print(f"평균 사망 나이 {65 + mean(ruined, 0):9.1f}{65 + mean(tr, 0):8.1f}")
print(f"간병 경험      {mean(ruined, 2):9.0%}{mean(tr, 2):8.0%}")
print(f"첫 10년 수익   {mean(ruined, 3):9.2%}{mean(tr, 3):8.2%}")

# 첫 10년 수익을 난수에서 다시 만든다(mulberry32 + 박스-뮬러, 씨앗 11)
M, state = 0xFFFFFFFF, 11

def U():
    global state
    state = (state + 0x6D2B79F5) & M
    t = ((state ^ (state >> 15)) * (state | 1)) & M
    t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & M)) & M
    return (t ^ (t >> 14)) / 4294967296

def normal():
    a = math.sqrt(-2 * math.log(1 - U()))
    return a * math.cos(2 * math.pi * U())

z = [[normal() for _ in range(45)] for _ in range(2000)]
s2 = math.log(1 + (0.11 / 1.03) ** 2)
m0, s1 = math.log(1.03) - s2 / 2, math.sqrt(s2)
full = [math.expm1(sum(m0 + s1 * a for a in row[:10]) / 10) for row in z]
same = sum(abs(full[i] - tr[i][3]) < 1e-12
           for i in range(2000) if tr[i][0] >= 10)
alive = sum(t[0] >= 10 for t in tr)
print(f"\n10년 넘게 산 경로 {alive}개 중 일치 {same}개")
print(f"짧게 산 경로 {2000 - alive}개,"
      f" 10년 모두 센 전체 평균 {sum(full) / 2000:.2%}")
assert same == alive
