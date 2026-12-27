"""10장: 생명표로 시작 확률과 중앙 나이를 다시 세고 화면 C01 과 맞춘다."""
import json
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch10/out/ 의 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"
q = json.loads((site / "data" / "lg_life.json").read_text("utf-8"))["q"]["ko"]

def survival(sex, mult=1.0):
    S = [1.0]
    for t in range(1, 110 - 65 + 1):
        S.append(S[-1] * (1 - min(1.0, q[sex][65 + t - 1] * mult)))
    return S

def starts(S, need=0.55, center=83, x=65):
    out = []
    for a in range(center - 5, center + 6):
        ok = a > x and a - x - 1 < len(S)
        out.append((a, need / 11 * S[a - x - 1] if ok else 0.0))
    total, running = sum(p for _, p in out), 0.0
    for a, p in out:
        running += p
        if running >= total / 2:
            return out, total, a

JS = r"""
const A = process.argv[1], fs = require("fs"), vm = require("vm");
globalThis.window = globalThis; window.__LANG = "ko";
globalThis.LGE = require(A + "/lg-engine.js");
let S; globalThis.LGUI = { mount: s => { S = s; } };
for (const f of ["lg-model.js", "lg-common.js", "screens/C01.js"])
  vm.runInThisContext(fs.readFileSync(A + "/" + f, "utf8"));
const D = { lg_life: require(A + "/../data/lg_life.json"),
            lg_cost: require(A + "/../data/lg_cost.json") };
const F = { n: LGM.num, money: LGM.money, pct: (x, d) => LGM.num(x * 100, d) + "%" };
const ch = { cols() {}, line() {}, table() {} };
const out = [{}, { sex: "f" }, { health: "poor" }].map(c =>
  S.calc(Object.assign({}, LGM.profile(), c), { D, F, charts: ch, W: 600, i: 0 })
   .k.slice(0, 2).map(x => x[1]).join(" / "));
console.log(JSON.stringify(out));
"""
run = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(site / "assets")],
                     capture_output=True, text=True, encoding="utf-8", check=True)
screen = json.loads(run.stdout)

cases = [("남성·보통", "m", 1.0), ("여성·보통", "f", 1.0), ("남성·나쁨", "m", 1.35)]
print("65세, 필요 55%, 시작 중심 83세")
print("경우        파이썬(확률/중앙)   화면 C01")
for (name, sex, mult), s in zip(cases, screen):
    _, total, median = starts(survival(sex, mult))
    print(f"{name:<9}{total:>8.1%} / {median}세      {s}")

rows, total, _ = starts(survival("m"))
print()
print("남성 시작 나이별 몫(지금 65세에서 본 확률)")
for a, p in rows:
    print(f"  {a}세: {p:.2%}")
print(f"  합계: {total:.2%}  (필요 확률 55% 중 {total / 0.55:.0%})")

ltc = json.loads((site / "data" / "lg_cost.json").read_text("utf-8"))["ltc_ko"]
print()
print("연령대 가운데 나이에서: 건보 인정률(2025)과 모형의 간병 중 비율")
for band in ltc["bands"][1:]:
    age = band["mid"]
    model = sum((1 - 1 / 4) ** (age - a) for a in range(78, 89) if age >= a)
    model *= 0.55 / 11
    print(f"  {band['band']:<8} 인정률 {band['rate']:>6.1%}   모형 {model:>6.1%}")
