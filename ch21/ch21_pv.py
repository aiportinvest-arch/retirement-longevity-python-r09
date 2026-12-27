"""21장 (b): 사이트 생명표(lg_life.json)로 A01 화면의 표를 다시 낸다."""
import json
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch21/out/ 의 출력을 읽는다")
    sys.exit(2)
text = (Path(root) / "site" / "data" / "lg_life.json").read_text("utf-8")
Q = json.loads(text)["q"]["ko"]

def life(q, x, mult=1.0):
    s = [1.0]
    for t in range(1, 111 - x):
        a = x + t - 1
        s.append(s[-1] * (1 - min(1.0, q[a] * mult)))
    return s

def factor(a):
    d = a - 65
    return 1 + d * (0.06 if d < 0 else 0.072)

def pv(a, s, x=65, r=0.02, month=120):
    f = factor(a)
    total = sum(f * s[t] / (1 + r) ** t
                for t in range(1, len(s)) if x + t > a)
    return 12 * month * total

s = life(Q["m"], 65)
print("65세 남, 월 120만원, 할인율 2%")
print("개시  비율   연 수령액   기대 현재가치")
for a in (60, 62, 63, 65, 67, 68, 70):
    print(f" {a}  {factor(a):.2f}  {1440 * factor(a):6.0f}만원"
          f"   {pv(a, s) / 10000:.3f}억원")
best = max(range(60, 71), key=lambda a: pv(a, s))
print(f"60~70세 가운데 가장 큰 개시 나이 {best}세")
print("할인율별 가장 큰 개시 나이(남/여)")
sf = life(Q["f"], 65)
for r in (0.0, 0.01, 0.02, 0.03, 0.04, 0.06):
    m = max(range(60, 71), key=lambda a: pv(a, s, r=r))
    f = max(range(60, 71), key=lambda a: pv(a, sf, r=r))
    print(f"  {r:.0%}: 남 {m}세, 여 {f}세")
poor = life(Q["m"], 65, 1.35)
good = life(Q["m"], 65, 0.8)
for name, t in (("건강 좋음", good), ("건강 나쁨", poor)):
    b = max(range(60, 71), key=lambda a: pv(a, t))
    print(f"{name}: 가장 큰 개시 나이 {b}세")
print("같은 비교를 지금 60세인 사람으로 하면")
s60 = life(Q["m"], 60)
vals = {a: pv(a, s60, x=60) for a in range(60, 71)}
top = max(vals, key=vals.get)
for a in (60, 65, 70):
    print(f"  {a}세 개시: {vals[a] / 10000:.3f}억원")
print(f"  가장 큰 개시 나이 {top}세")
