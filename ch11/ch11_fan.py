"""11장: careFan 을 파이썬으로 다시 쓰고 사이트 함수의 결과와 맞춘다."""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch11/out/ 의 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"
q = json.loads((site / "data" / "lg_life.json").read_text("utf-8"))["q"]["ko"]["m"]
MASK = 0xFFFFFFFF
S = [1.0]
for t in range(1, 110 - 65 + 1):
    S.append(S[-1] * (1 - min(1.0, q[65 + t - 1])))

def rng(seed):
    state = seed

    def draw():
        nonlocal state
        state = (state + 0x6D2B79F5) & MASK
        t = ((state ^ (state >> 15)) * (state | 1)) & MASK
        t ^= (t + ((t ^ (t >> 7)) * (t | 61) & MASK)) & MASK
        return ((t ^ (t >> 14)) & MASK) / 4294967296

    return draw

def years(mode, paths=3000, seed=31):
    """경로마다 살아 있는 동안 간병을 받은 햇수를 센다(65세 남성)."""
    U, out = rng(seed), []
    for _ in range(paths):
        u0 = U()
        death = next((t for t in range(1, len(S)) if S[t] <= u0), len(S))
        u1, u2, u3 = U(), U(), U()
        count = 0
        if u1 < 0.55:
            start = 83 - 5 + math.floor(u2 * 11)
            if mode == "d":
                dur = min(25, math.ceil(math.log(1 - u3) / math.log(1 - 1 / 4)))
            else:
                dur = int(mode)
            count = sum(1 for t in range(1, len(S))
                        if t <= death and start <= 65 + t < start + dur)
        out.append(count)
    return out

JS = r"""
const A = process.argv[1], fs = require("fs"), vm = require("vm");
globalThis.window = globalThis; window.__LANG = "ko";
globalThis.LGE = require(A + "/lg-engine.js");
for (const f of ["lg-model.js", "lg-common.js"])
  vm.runInThisContext(fs.readFileSync(A + "/" + f, "utf8"));
const D = { lg_life: require(A + "/../data/lg_life.json") };
const out = ["2", "5", "8", "d"].map(k => {
  const v = Object.assign({}, LGM.profile(), { careDur: k });
  return LGC.careFan(D, v, { paths: 3000 }).yrs;
});
console.log(JSON.stringify(out));
"""
run = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(site / "assets")],
                     capture_output=True, text=True, encoding="utf-8", check=True)
site_years = json.loads(run.stdout)

print("설정          받은 비율  평균 햇수  5년 이상  경로 일치")
for mode, theirs in zip(["2", "5", "8", "d"], site_years):
    mine = years(mode)
    got = [y for y in mine if y > 0]
    name = "평균 4년 분포" if mode == "d" else f"{mode}년 고정"
    same = sum(a == b for a, b in zip(mine, theirs))
    print(f"{name:<10}{len(got) / len(mine):>8.1%}{sum(got) / len(got):>9.2f}년"
          f"{sum(y >= 5 for y in got) / len(got):>9.1%}{same:>7}/3000")

closed = sum(0.55 / 11 * S[a - 65 - 1] for a in range(78, 89))
print()
print(f"닫힌 식(시작 해 직전까지 생존): {closed:.1%}")
for seed in [31, 7, 100, 2024]:
    got = [y for y in years("d", seed=seed) if y > 0]
    print(f"씨앗 {seed:>4}: 간병 경로 {len(got)}개({len(got) / 3000:.1%}), "
          f"평균 {sum(got) / len(got):.2f}년")
many = years("d", paths=60000)
got = [y for y in many if y > 0]
print(f"경로 60,000개: 간병 경로 {len(got) / len(many):.1%}, "
      f"평균 {sum(got) / len(got):.2f}년")
