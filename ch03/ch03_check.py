"""3장: 실제 생명표로 L03의 세 곡선과 L06의 세 나라를 맞춰 본다."""
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch03/out/ 의 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"

js = """
const E = require(process.argv[1]);
const Q = require(process.argv[2]).q;
const row = S => [E.planAge(S, 65, 0.1), E.expect(S)];
console.log(JSON.stringify({
  g: [0, 0.01, 0.02, 0.03].map(g => row(E.life(Q.ko.m, 65, { g }))),
  c: ["m", "f"].map(s => ["ko", "en", "es"].map(k => row(E.life(Q[k][s], 65))))
}));
"""
cmd = [os.environ.get("NODE", "node"), "-e", js,
       str(site / "assets" / "lg-engine.js"), str(site / "data" / "lg_life.json")]
ref = json.loads(subprocess.run(cmd, capture_output=True, check=True,
                                encoding="utf-8").stdout)
Q = json.loads((site / "data" / "lg_life.json").read_text(encoding="utf-8"))["q"]


def row(q, g=0.0):
    S = [1.0]
    for t in range(1, 46):
        S.append(S[-1] * (1 - min(1, q[64 + t] * (1 - g) ** (t - 1))))
    plan = next((65 + t for t in range(1, 46) if S[t] < 0.1), 110)
    return plan, sum(S[1:]) + 0.5


worst = 0.0
print("L03 (한국 남 65세)")
for g, (plan_n, e_n) in zip((0, 0.01, 0.02, 0.03), ref["g"]):
    plan, e = row(Q["ko"]["m"], g)
    worst = max(worst, abs(e - e_n), abs(plan - plan_n))
    print(f"  g={g:.0%}: 계획 {plan}세  기대여명 {e:.2f}년")

print("L06 (65세, 개선 없음)   계획 나이 / 기대여명")
for sex, name, rows in (("m", "남", ref["c"][0]), ("f", "여", ref["c"][1])):
    for (k, ctry), (plan_n, e_n) in zip(
            (("ko", "한국"), ("en", "미국"), ("es", "멕시코")), rows):
        plan, e = row(Q[k][sex])
        worst = max(worst, abs(e - e_n), abs(plan - plan_n))
        print(f"  {name} {ctry}: {plan}세  {e:.1f}년")
print(f"node 값과의 최대 차 {worst:.0e}")
