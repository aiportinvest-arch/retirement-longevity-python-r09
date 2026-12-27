"""5장: 화면 L05의 식을 실제 생명표(node의 life)로 다시 계산한다."""
import json, math, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch05/out/ 의 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"

js = """
const E = require(process.argv[1]);
const Q = require(process.argv[2]).q.ko;
console.log(JSON.stringify({m: E.life(Q.m, 65), f: E.life(Q.f, 65),
  good: E.life(Q.m, 65, { mult: 0.8 })}));
"""
cmd = [os.environ.get("NODE", "node"), "-e", js,
       str(site / "assets" / "lg-engine.js"), str(site / "data" / "lg_life.json")]
S = json.loads(subprocess.run(cmd, capture_output=True, check=True,
                              encoding="utf-8").stdout)


def run(curve, p75, p88):
    lg = lambda p: math.log(p / (1 - p))
    b = (lg(p88) - lg(p75)) / 13
    a0 = lg(p75) - b * 75
    P = lambda a: 1 / (1 + math.exp(-(a0 + b * a)))
    years = sum(curve[t] * P(65 + t) for t in range(1, len(curve)))
    death = sum((curve[t - 1] - curve[t]) * P(65 + t)
                for t in range(1, len(curve)))
    return years, death, P


cases = [("남, 처음 값", "m", 0.0925, 0.2118), ("남, 88세 31.18%", "m", 0.0925, 0.3118),
         ("여", "f", 0.0925, 0.2118), ("남, 건강 좋음", "good", 0.0925, 0.2118)]
for name, key, p75, p88 in cases:
    years, death, P = run(S[key], p75, p88)
    print(f"{name}: 치매 기간 {years:.1f}년  사망 때 치매 {death:.0%}")

_, _, P = run(S["m"], 0.0925, 0.2118)
print("\n곡선: " + "  ".join(f"{a}세 {P(a):.1%}" for a in (65, 75, 85)))
print("      " + "  ".join(f"{a}세 {P(a):.1%}" for a in (88, 95, 100)))

cost = json.loads((site / "data" / "lg_cost.json").read_text(encoding="utf-8"))
print("\n장기요양 인정자 중 인지지원등급 비중(2025)")
for band in cost["ltc_ko"]["bands"][1:]:
    print(f"  {band['band']:8} {band['cog']:5.1%}   인정률 {band['rate']:5.1%}")
