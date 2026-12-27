"""6장: 사이트의 medBase·medPV(node)를 파이썬 값과 맞춘다(한국 판)."""
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch06/out/ 의 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"

js = """
globalThis.window = globalThis; window.__LANG = "ko";
const A = process.argv[1], fs = require("fs"), vm = require("vm");
globalThis.LGE = require(A + "/lg-engine.js");
for (const f of ["lg-model.js", "lg-common.js"])
  vm.runInThisContext(fs.readFileSync(A + "/" + f, "utf8"));
const read = n => JSON.parse(fs.readFileSync(A + "/../data/" + n, "utf8"));
const D = { lg_life: read("lg_life.json"), lg_cost: read("lg_cost.json") };
const v = LGM.CC.ko.d, out = {};
for (const [k, o] of Object.entries({ base: {}, poor: { health: "poor" },
  good: { health: "good" }, scale: { medScale: 1.2 }, pi3: { medPi: 3 } })) {
  const w = Object.assign({}, v, o), b = LGC.medBase(D, w);
  const S = LGC.S(D, w), pi = w.medPi / 100, r = w.r / 100;
  out[k] = [b(65), b(85), b(100), b(66) * (1 + pi) * S[1] / (1 + r),
    LGE.medPV(b, w.x, S, pi, r, 110 - w.x)];
}
console.log(JSON.stringify(out));
"""
cmd = [os.environ.get("NODE", "node"), "-e", js, str(site / "assets")]
ref = json.loads(subprocess.run(cmd, capture_output=True, check=True,
                                encoding="utf-8").stdout)
names = {"base": "처음 값", "poor": "건강 나쁨", "good": "건강 좋음",
         "scale": "배율 1.2", "pi3": "초과 상승 3%"}
print("만원     65세    85세   100세   생애 현재가치")
for k, (a, b, c, _, pv) in ref.items():
    print(f"{a:7.1f} {b:7.1f} {c:7.1f}  {pv:7.0f}   {names[k]}")

C = json.loads((site / "data" / "lg_cost.json").read_text(encoding="utf-8"))["ko"]
i = C["mid"].index(62)
at65 = C["own"][i] + (C["own"][i + 1] - C["own"][i]) * (65 - 62) / 5
print(f"\n65세 손계산: {C['own'][i]} + ({C['own'][i+1]} - {C['own'][i]})"
      f" x 3/5 = {at65:.3f}")
print(f"node 와의 차 {abs(at65 - ref['base'][0]):.0e}")
print(f"생애 현재가치의 첫 항(66세) {ref['base'][3]:.1f}만원")
