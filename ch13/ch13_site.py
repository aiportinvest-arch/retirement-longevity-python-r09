"""실제 생명표로 careFan 을 다시 계산해 사이트 값과 맞춘다."""
import json, math, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("사이트 소스가 없으면 ch13/out/ 의 출력을 읽는다")
    sys.exit(2)
SITE = Path(os.environ["AIPORT_ROOT"]) / "site"
JS = """globalThis.window=globalThis; window.__LANG="ko";
const A=process.argv[1], fs=require("fs"), vm=require("vm");
globalThis.LGE=require(A+"/assets/lg-engine.js");
for(const f of ["lg-model.js","lg-common.js"])
  vm.runInThisContext(fs.readFileSync(A+"/assets/"+f,"utf8"));
const D={lg_life:JSON.parse(fs.readFileSync(A+"/data/lg_life.json"))};
const v=LGM.profile(), f=LGC.careFan(D,v);
console.log(JSON.stringify({v, q:D.lg_life.q.ko[v.sex],
  site:[f.mean,f.reserve(.75),f.reserve(.9),f.reserve(.99)]}));"""
js = json.loads(subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(SITE)],
    check=True, capture_output=True, encoding="utf-8").stdout)
v, q, M = js["v"], js["q"], 0xFFFFFFFF
state = 31  # 사이트의 난수(mulberry32), 씨앗 31

def U():
    global state
    state = (state + 0x6D2B79F5) & M
    t = ((state ^ (state >> 15)) * (state | 1)) & M
    t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & M)) & M
    return (t ^ (t >> 14)) / 4294967296

S = [1.0]
for t in range(110 - v["x"]):
    S.append(S[-1] * (1 - min(1.0, q[v["x"] + t])))
pv = []
for _ in range(3000):
    u = U()
    T = next((t for t in range(1, len(S)) if S[t] <= u), len(S))
    u1, u2, u3, p = U(), U(), U(), 0.0
    if u1 < v["need"] / 100:
        a0 = v["careStart"] - 5 + int(u2 * 11)
        dur = min(25, math.ceil(math.log(1 - u3) / math.log(0.75)))
        for t in range(1, len(S)):
            if t <= T and a0 <= v["x"] + t < a0 + dur:
                p += 12 * v["careMonthly"] * 1.01 ** t / 1.02 ** t
    pv.append(p)
pv.sort()

def quantile(p):
    i = (len(pv) - 1) * p
    a = int(i)
    return pv[a] + (pv[min(a + 1, len(pv) - 1)] - pv[a]) * (i - a)

mine = [sum(pv) / len(pv)] + [quantile(p) for p in (0.75, 0.9, 0.99)]
print("항목        파이썬    사이트 (만원)")
for name, a, b in zip(("평균", "75%", "90%", "99%"), mine, js["site"]):
    print(f"{name:<6}{a:10,.1f}{b:10,.1f}")
    assert abs(a - b) < 1e-6
