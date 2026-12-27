"""7장: 생명표를 읽어 보험료 현재가치를 세고, 사이트 화면 계산과 맞춘다."""
import json
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch07/out/ 의 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"
life = json.loads((site / "data" / "lg_life.json").read_text("utf-8"))
q = life["q"]["ko"]["m"]                      # 한국 남성 사망 확률(나이별)

S = [1.0]                                     # S[t]: 65세가 t년 뒤 살아 있을 확률
for t in range(1, 110 - 65 + 1):
    S.append(S[-1] * (1 - min(1.0, q[65 + t - 1])))

def pv(base, growth, rate=0.02):
    """해마다 (보험료 x 생존확률)을 할인해 더한다."""
    return sum(base * (1 + growth) ** (t - 1) * S[t] / (1 + rate) ** t
               for t in range(1, len(S)))

base = 12 * 400 * (7.19 / 200 + 0.009448 / 2)

# 같은 입력을 화면 M03의 calc 함수에 넣어 결과 문자열을 받는다.
JS = r"""
const A = process.argv[1], fs = require("fs"), vm = require("vm");
globalThis.window = globalThis; window.__LANG = "ko";
globalThis.LGE = require(A + "/lg-engine.js");
let S; globalThis.LGUI = { mount: s => { S = s; } };
for (const f of ["lg-model.js", "lg-common.js", "screens/M03.js"])
  vm.runInThisContext(fs.readFileSync(A + "/" + f, "utf8"));
const D = { lg_life: require(A + "/../data/lg_life.json") };
const F = { n: LGM.num, money: LGM.money }, ch = { line() {}, table() {} };
const out = [3, 5, 0].map(gr => {
  const v = Object.assign({}, LGM.profile(), { pay: 400, hr: 7.19, gr });
  const r = S.calc(v, { D, F, charts: ch, W: 600, i: 0 });
  return r.k[1][1];
});
console.log(JSON.stringify(out));
"""
node = os.environ.get("NODE", "node")
run = subprocess.run([node, "-e", JS, str(site / "assets")], check=True,
                     capture_output=True, text=True, encoding="utf-8")
screen = json.loads(run.stdout)

print(f"첫 해 보험료: {base:.1f}만원")
print(f"65세 남성이 85세에 살아 있을 확률: {S[20]:.1%}")
print()
print("증가율   파이썬 현재가치   화면 함수")
for g, s in zip([0.03, 0.05, 0.0], screen):
    print(f"{g:>5.0%}   {pv(base, g):>12,.0f}만원   {s:>10}")

print()
print("생존확률을 곱하지 않고 45년을 모두 낸다고 두면")
full = sum(base * 1.03 ** (t - 1) / 1.02 ** t for t in range(1, len(S)))
print(f"  증가율 3%: {full:,.0f}만원 (생존 반영의 {full / pv(base, 0.03):.2f}배)")
print(f"할인율 0%, 증가율 3%: {pv(base, 0.03, 0.0):,.0f}만원")
