"""2장: 실제 생명표로 부부 해 수를 내고 사이트 엔진(node)과 맞춘다."""
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch02/out/ 의 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"

js = """
const E = require(process.argv[1]);
const Q = require(process.argv[2]).q.ko;
const out = [["f", 62], ["f", 72], ["m", 62]].map(([sx, xs]) => {
  const n = 110 - Math.min(65, xs);
  const a = E.life(Q.m, 65, { n }), b = E.life(Q[sx], xs, { n });
  return [E.both, E.either, E.exactlyOne].map(f => E.sum(f(a, b).slice(1)));
});
console.log(JSON.stringify(out));
"""
cmd = [os.environ.get("NODE", "node"), "-e", js,
       str(site / "assets" / "lg-engine.js"), str(site / "data" / "lg_life.json")]
node = json.loads(subprocess.run(cmd, capture_output=True, check=True,
                                 encoding="utf-8").stdout)
Q = json.loads((site / "data" / "lg_life.json").read_text(encoding="utf-8"))["q"]


def life(q, x, n):
    S = [1.0]
    for t in range(1, n + 1):
        a = x + t - 1
        S.append(S[-1] * (1 - min(1, q[a] if a < len(q) else 1)))
    return S


cases = [("f", 62, "배우자 62세 여"), ("f", 72, "배우자 72세 여"),
         ("m", 62, "배우자 62세 남")]
for (sx, xs, name), ref in zip(cases, node):
    n = 110 - min(65, xs)
    Sa, Sb = life(Q["ko"]["m"], 65, n), life(Q["ko"][sx], xs, n)
    both = sum(a * b for a, b in zip(Sa[1:], Sb[1:]))
    either = sum(1 - (1 - a) * (1 - b) for a, b in zip(Sa[1:], Sb[1:]))
    one = either - both
    gap = max(abs(u - v) for u, v in zip((both, either, one), ref))
    print(f"{name}: 둘 다 {both:.1f}  한 명 이상 {either:.1f}"
          f"  한 명만 {one:.1f}  (node 차 {gap:.0e})")
    if xs == 62 and sx == "f":
        print("  내 나이별 둘 다 / 한 명 이상 / 한 명만")
        for age in (75, 85, 95):
            t = age - 65
            b, e = Sa[t] * Sb[t], 1 - (1 - Sa[t]) * (1 - Sb[t])
            print(f"   {age}세  {b * 100:5.1f}%  {e * 100:5.1f}%"
                  f"  {(e - b) * 100:5.1f}%")
