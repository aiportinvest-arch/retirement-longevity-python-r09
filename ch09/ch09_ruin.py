"""9장: M05 의 '소진 확률' 열에 의료비와 간병비의 물가가 각각 얼마나 드는지 나눈다."""
import json
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch09/out/ 의 출력을 읽는다")
    sys.exit(2)
assets = Path(root) / "site" / "assets"

JS = r"""
const A = process.argv[1], fs = require("fs"), vm = require("vm");
globalThis.window = globalThis; window.__LANG = "ko";
globalThis.LGE = require(A + "/lg-engine.js");
for (const f of ["lg-model.js", "lg-common.js"])
  vm.runInThisContext(fs.readFileSync(A + "/" + f, "utf8"));
const D = { lg_life: require(A + "/../data/lg_life.json"),
            lg_cost: require(A + "/../data/lg_cost.json") };
const v0 = Object.assign({}, LGM.profile(), { medPi: 1 });
const rows = [0, 1, 2, 3, 4, 5].map(p => {
  const v = Object.assign({}, v0, { medPi: p }), care = LGC.careCfg(v);
  return [p,
    LGC.mc(D, v).pRuin,                                  // 화면과 같음
    LGC.mc(D, v, { care: LGC.careCfg(v0) }).pRuin,       // 의료비만 올림
    LGC.mc(D, v, { med: LGC.med(D, v0) }).pRuin,         // 간병비만 올림
    LGC.mc(D, v, { care: null }).pRuin];                 // 간병 없음
});
console.log(JSON.stringify(rows));
"""
run = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(assets)],
                     capture_output=True, text=True, encoding="utf-8", check=True)
rows = json.loads(run.stdout)

print("자산이 바닥날 확률(2,000경로, 씨앗 11)")
print("초과율   화면과 같음   의료비만   간병비만   간병 없음")
for p, both, med_only, care_only, none in rows:
    print(f"{p:>4}%{both:>12.2%}{med_only:>11.2%}{care_only:>11.2%}{none:>11.2%}")

base = rows[0]
top = rows[5]
print()
print("0%에서 5%로 갈 때 늘어난 몫")
for name, i in [("화면과 같음", 1), ("의료비만", 2), ("간병비만", 3), ("간병 없음", 4)]:
    print(f"  {name}: {(top[i] - base[i]) * 100:+.2f}%p")
print("('의료비만'과 '간병비만'은 다른 쪽을 초과율 1%에 묶은 값이다)")
