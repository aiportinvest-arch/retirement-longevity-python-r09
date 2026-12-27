"""R04 의 이분 탐색을 파이썬에서 돌리고 화면 값과 맞춘다."""
import json, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("사이트 소스가 없으면 ch18/out/ 의 출력을 읽는다")
    sys.exit(2)
SITE = Path(os.environ["AIPORT_ROOT"]) / "site"
# node 는 한 줄에 (연 지출, 경로 수)를 받아 소진 확률을 돌려준다
JS = """globalThis.window=globalThis; window.__LANG="ko";
const A=process.argv[1], fs=require("fs"), vm=require("vm");
const run=f=>vm.runInThisContext(fs.readFileSync(A+"/assets/"+f,"utf8"));
globalThis.LGE=require(A+"/assets/lg-engine.js");
run("lg-model.js"); run("lg-common.js");
const read=n=>JSON.parse(fs.readFileSync(A+"/data/"+n+".json"));
const D={lg_life:read("lg_life"), lg_cost:read("lg_cost")}, v=LGM.profile();
console.log(JSON.stringify(LGC.mcp(D,v,{paths:1000}).B0));
require("readline").createInterface({input:process.stdin}).on("line",s=>{
  const [spend,paths]=s.split(" ").map(Number);
  console.log(LGC.mc(D,v,{spend,paths}).pRuin)});"""
node = subprocess.Popen(
    [os.environ.get("NODE", "node"), "-e", JS, str(SITE)],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8")
b0 = float(node.stdout.readline())
calls = 0

def ruin(spend, paths=1000):
    global calls
    calls += 1
    node.stdin.write(f"{spend!r} {paths}\n")
    node.stdin.flush()
    return float(node.stdout.readline())

def sustain(target, paths=1000):
    lo, hi = 0.0, b0 * 0.5 + 12 * 120 + 1
    for _ in range(24):
        m = (lo + hi) / 2
        if ruin(m, paths) <= 1 - target + 1e-12:
            lo = m
        else:
            hi = m
    return lo

print("목표   월 지출  (1,000경로)")
result = {}
for t in (0.7, 0.8, 0.9, 0.95):
    result[t] = sustain(t)
    print(f"{t:.0%} {result[t] / 12:8.1f}만원")
assert [round(result[t] / 12) for t in result] == [329, 297, 263, 240]

s = result[0.9]
print(f"\n연 지출 {s:,.1f}만원, 자산 대비 {s / b0:.1%}")
for label, x in (("한도", s), ("한도의 105%", s * 1.05)):
    print(f"{label:<8} 1,000경로 {ruin(x):6.1%}  2,000경로"
          f" {ruin(x, 2000):6.1%}")
two = sustain(0.9, 2000)
print(f"2,000경로의 90% 한도: 월 {two / 12:.1f}만원")
print(f"몬테카를로를 부른 횟수: {calls}")
node.stdin.close()
node.wait()
