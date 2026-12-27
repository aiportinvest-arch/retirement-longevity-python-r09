"""1장: 사이트 엔진(node)과 파이썬 식을 실제 생명표로 맞춰 본다."""
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch01/out/ 의 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"
D = json.loads((site / "data" / "lg_life.json").read_text(encoding="utf-8"))

js = """
const E = require(process.argv[1]);
const D = require(process.argv[2]);
const run = (sex, x, mult) => E.life(D.q.ko[sex], x, { mult });
console.log(JSON.stringify([run("m", 65, 1), run("f", 65, 1),
  run("m", 65, 1.35), run("m", 75, 1)]));
"""
cmd = [os.environ.get("NODE", "node"), "-e", js,
       str(site / "assets" / "lg-engine.js"), str(site / "data" / "lg_life.json")]
node = json.loads(subprocess.run(cmd, capture_output=True, check=True,
                                 encoding="utf-8").stdout)

def life(q, x, mult=1.0):
    S = [1.0]
    for t in range(1, 110 - x + 1):
        a = x + t - 1
        base = q[a] if a < len(q) else 1
        S.append(S[-1] * (1 - min(1, base * mult)))
    return S

def plan_age(S, x, p):
    return next((x + t for t in range(1, len(S)) if S[t] < p), x + len(S) - 1)

def expect(S):
    return sum(S[1:]) + 0.5


cases = [("m", 65, 1.0, "남 65세"), ("f", 65, 1.0, "여 65세"),
         ("m", 65, 1.35, "남 65세 건강 나쁨"), ("m", 75, 1.0, "남 75세")]
for (sex, x, mult, name), Sn in zip(cases, node):
    S = life(D["q"]["ko"][sex], x, mult)
    gap = max(abs(a - b) for a, b in zip(S, Sn))
    print(f"{name}: 계획 {plan_age(S, x, 0.1)}세 여명 {expect(S):.2f}년"
          f" 90세 {S[90 - x] * 100:.1f}%  node 차 {gap:.0e}")

print("\n기대여명 대조(남): 이 식 / 통계청 표 / 차")
K = D["kosis"]["e0_check"]["m"]
for a in (0, 65, 75, 85):
    e = expect(life(D["q"]["ko"]["m"], a))
    print(f"  {a:2}세  {e:7.3f}  {K[str(a)]:7.3f}  {e - K[str(a)]:+.3f}")
