"""사이트의 시험을 임시 폴더에서 돌리고 화면이 읽는 결과와 맞춘다."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = os.environ.get("AIPORT_ROOT")
if not ROOT:
    print("사이트 소스가 없으면 ch30/out/ 의 출력을 읽는다")
    sys.exit(2)
NODE = os.environ.get("NODE", "node")
ROOT = Path(ROOT)


def run(cmd, cwd, env):
    r = subprocess.run(cmd, cwd=cwd, env=env, check=True,
                       capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip().splitlines()


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


shown = load(ROOT / "site" / "data" / "lg_tests.json")
env = dict(os.environ, PYTHONUTF8="1")
env["PATH"] = str(Path(NODE).parent) + os.pathsep + env["PATH"]

with tempfile.TemporaryDirectory() as tmp:
    w = Path(tmp)                     # 시험이 파일을 써서 옮겨 돌린다
    for d in ("site", "src", "test"):
        shutil.copytree(ROOT / d, w / d)
    (w / "_run").mkdir()
    print(run([NODE, "test/engine.test.js"], w, env)[-1])
    py = run([sys.executable, "-B", "test/verify_independent.py"], w, env)
    print(next(x for x in py if x.startswith("independent")))
    for line in py:
        if "Monte Carlo run-out" in line:
            body = line.split("chance ")[1].split("'")[0]
            print("   ", body)
    fresh = load(w / "test" / "engine_js_result.json")
    print(run([NODE, "test/consistency.test.js"], w, env)[-1])
    print(run([NODE, "test/smoke.js"], w, env)[0])

a = [(x[0], x[1]) for x in shown["items"]]
b = [(x[0], x[1]) for x in fresh["items"]]
print("화면 E03 이 읽는 파일과 새로 돌린 결과")
print(f"  엔진 시험 {shown['n']}건, 이름·통과 일치: {a == b}")
old = [(x[0].split(":")[0], x[1]) for x in shown["indep"]["items"]]
new = [(x[0].split(":")[0], x[1]) for x in fresh["indep"]["items"]]
print(f"  독립 대조 {shown['indep']['n']}건, 일치: {old == new}")
kinds = {}
for name, _ in new:
    key = name.split()[0]
    kinds[key] = kinds.get(key, 0) + 1
print("  독립 대조 구성(이름의 첫 낱말)")
parts = [f"{k} {v}" for k, v in kinds.items()]
print("   ", ", ".join(parts[:4]))
print("   ", ", ".join(parts[4:]))
