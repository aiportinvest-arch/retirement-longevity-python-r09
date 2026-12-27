"""8장: 내 부담 식과 난수기를 파이썬으로 쓰고, 화면 M04 함수와 맞춘다."""
import json
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch08/out/ 의 출력을 읽는다")
    sys.exit(2)
assets = Path(root) / "site" / "assets"
CAP = [90, 112, 112, 173, 173, 326, 326, 446, 536, 843]
MASK = 0xFFFFFFFF

def rng(seed):
    """사이트 엔진과 같은 32비트 난수기."""
    state = seed & MASK

    def draw():
        nonlocal state
        state = (state + 0x6D2B79F5) & MASK
        t = state
        t = ((t ^ (t >> 15)) * (t | 1)) & MASK
        t ^= (t + ((t ^ (t >> 7)) * (t | 61) & MASK)) & MASK
        return ((t ^ (t >> 14)) & MASK) / 4294967296

    return draw

JS = r"""
const A = process.argv[1], fs = require("fs"), vm = require("vm");
globalThis.window = globalThis; window.__LANG = "ko";
globalThis.LGE = require(A + "/lg-engine.js");
let S; globalThis.LGUI = { mount: s => { S = s; } };
for (const f of ["lg-model.js", "lg-common.js", "screens/M04.js"])
  vm.runInThisContext(fs.readFileSync(A + "/" + f, "utf8"));
const D = { lg_life: require(A + "/../data/lg_life.json"),
            lg_cost: require(A + "/../data/lg_cost.json") };
const F = { n: LGM.num, money: LGM.money, pct: (x, d) => (x * 100).toFixed(d) + "%" };
const ch = { cols() {}, table() {} };
const base = Object.assign({}, LGM.profile(), { cost: 4000, age: 75, dec: 5 });
base.spendM = base.spend / 12;
const cases = [{}, { dec: 10 }, { spend: 3600, spendM: 300 }, { age: 65 }, { age: 85 }];
const rows = cases.map(c => {
  const r = S.calc(Object.assign({}, base, c), { D, F, charts: ch, W: 600 });
  return r.k.map(x => x[1]);
});
const med = LGC.med(D, base);
const ruin = (own, seed) => LGC.mc(D, base, { paths: 2000, seed,
  med: (a, t) => med(a, t) + (a === 75 ? own : 0) }).pRuin;
const seeds = [11, 23, 35, 47, 59].map(k =>
  [k, ruin(0, k), ruin(173, k) - ruin(0, k), ruin(173, k + 100) - ruin(0, k)]);
const U = LGE.rng(11);
console.log(JSON.stringify({ rows, seeds, first: [U(), U(), U()] }));
"""
node = os.environ.get("NODE", "node")
run = subprocess.run([node, "-e", JS, str(assets)], capture_output=True,
                     text=True, encoding="utf-8", check=True)
res = json.loads(run.stdout)

U = rng(11)
mine = [U() for _ in range(3)]
print("씨앗 11의 처음 세 난수")
for a, b in zip(mine, res["first"]):
    print(f"  파이썬 {a:.10f}   엔진 {b:.10f}   {'일치' if a == b else '다름'}")

print()
print("내 부담 = min(총 의료비 x 20%, 분위 상한), 만원")
print("총 의료비   분위3   분위5   분위8   분위10")
for cost in [1000, 4000, 8000]:
    cells = "".join(f"{min(cost * 0.2, CAP[d - 1]):>8.0f}" for d in [3, 5, 8, 10])
    print(f"{cost:>8}{cells}")

print()
print("화면 M04 함수의 결과(가상 입력)")
names = ["처음 값", "10분위", "월 지출 300", "나이 65세", "나이 85세"]
print(f"{'경우':<10}{'내 부담':>8}{'병 없음':>9}{'병 있음':>9}")
for name, row in zip(names, res["rows"]):
    print(f"{name:<10}{row[0]:>9}{row[2]:>9}{row[3]:>9}")

print()
print("사이트 엔진으로 씨앗 바꾸기(내 부담 173만원, 75세, 2,000경로)")
print("씨앗   병 없음   같은 난수 차이   다른 난수 차이")
for k, base_p, same, other in res["seeds"]:
    print(f"{k:>3}{base_p:>10.2%}{same * 100:>+13.2f}%p{other * 100:>+13.2f}%p")
