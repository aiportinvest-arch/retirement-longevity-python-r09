"""12장: C03 생존 가중 값과 C04 부담 구조를 파이썬으로 세고 화면과 맞춘다."""
import json
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch12/out/ 의 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"
q = json.loads((site / "data" / "lg_life.json").read_text("utf-8"))["q"]["ko"]["m"]
S = [1.0]
for t in range(1, 110 - 65 + 1):
    S.append(S[-1] * (1 - min(1.0, q[65 + t - 1])))
path = [1200, 1200, 642, 642]                # 재가 2년, 시설 2년(연 만원)
if_start, weighted = 0.0, 0.0
for k, c in enumerate(path):
    t = 18 + k                               # 83세 = 18년 뒤
    g = c * 1.01 ** t / 1.02 ** t
    if_start += g
    weighted += g * S[t]

def care_split(use, limit=180, rate=15):
    covered = min(use, limit)
    insurer = covered * (1 - rate / 100)
    return insurer, use - insurer

JS = r"""
const A = process.argv[1], fs = require("fs"), vm = require("vm");
globalThis.window = globalThis; window.__LANG = "ko";
globalThis.LGE = require(A + "/lg-engine.js");
let S; globalThis.LGUI = { mount: s => { S = s; } };
for (const f of ["lg-model.js", "lg-common.js"])
  vm.runInThisContext(fs.readFileSync(A + "/" + f, "utf8"));
const D = { lg_life: require(A + "/../data/lg_life.json") };
const F = { n: LGM.num, money: LGM.money, pct: (x, d) => LGM.num(x * 100, d) + "%" };
const ch = { cols() {}, bars() {}, table() {} };
const run = (id, extra) => {
  vm.runInThisContext(fs.readFileSync(A + "/screens/" + id + ".js", "utf8"));
  const v = Object.assign({}, LGM.profile());
  S.inputs().forEach(d => { if (d.id) v[d.id] = d.value; });
  return S.calc(Object.assign(v, extra), { D, F, charts: ch, W: 600 }).k.map(x => x[1]);
};
console.log(JSON.stringify({ c03: run("C03", {}),
  c04: [100, 180, 250, 600].map(u => run("C04", { careMonthly: u })) }));
"""
run = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(site / "assets")],
                     capture_output=True, text=True, encoding="utf-8", check=True)
res = json.loads(run.stdout)

print("C03        파이썬      화면")
print(f"현재가치  {if_start:>7,.0f}만원  {res['c03'][1]}")
print(f"생존 가중 {weighted:>7,.0f}만원  {res['c03'][2]}")
print(f"필요 확률 55%까지 곱하면 {weighted * 0.55:,.0f}만원(화면에 없는 값)")

print()
print("C04: 월 한도 180만원, 본인부담률 15% (만원)")
print("월 비용   공적   내 몫 | 화면 공적  화면 내 몫")
for use, row in zip([100, 180, 250, 600], res["c04"]):
    pub, own = care_split(use)
    print(f"{use:>6}{pub:>8.0f}{own:>7.0f} | {row[1]:>9}{row[2]:>10}")

print()
print("내 몫으로 금융자산 5억원을 나눈 개월 수")
for use in [250, 600]:
    own = care_split(use)[1]
    print(f"  월 {use}만원: {50000 / own:,.0f}개월  (연 {own * 12:,.0f}만원)")
