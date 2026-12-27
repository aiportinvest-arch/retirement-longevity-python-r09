"""24장 (b): 사이트 생명표로 A05 화면 값을 내고 가정을 흔든다."""
import json
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch24/out/ 의 출력을 읽는다")
    sys.exit(2)
text = (Path(root) / "site" / "data" / "lg_life.json").read_text("utf-8")
Q = json.loads(text)["q"]["ko"]

def life(sex, x, mult=1.0):
    s = [1.0]
    for t in range(1, 111 - x):
        s.append(s[-1] * (1 - min(1.0, Q[sex][x + t - 1] * mult)))
    return s

def annuity(s, r):
    return sum(s[t] / (1 + r) ** t for t in range(1, len(s)))

def implied(s, price):
    lo, hi = -0.05, 0.25
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if annuity(s, m) > price else (lo, m)
    return lo

s, price = life("m", 65), 100 / 7.0
nom = 1.02 * 1.02 - 1
for name, r in (("정액(명목)", nom), ("물가연동", 0.02)):
    f = annuity(s, r)
    print(f"{name}: 할인율 {r:.2%} 공정가 {f:.2f} 마크업 {price / f - 1:+.1%}")
print(f"내재 수익률 {implied(s, price):.2%}")
print("기대 물가별 마크업(정액)")
for inf in (0, 1, 2, 3, 4):
    r = 1.02 * (1 + inf / 100) - 1
    print(f"  물가 {inf}%: {price / annuity(s, r) - 1:+6.1%}")
print("할인율  공정가  공정 지급률  견적 마크업")
for rr in range(7):
    f = annuity(s, rr / 100)
    print(f"  {rr}%   {f:6.2f}     {1 / f:5.1%}      {price / f - 1:+6.1%}")
print("같은 견적을 다른 가입자에게(정액, 명목 4.04%)")
for name, t in (("65세 남", s), ("65세 여", life("f", 65)),
                ("70세 남", life("m", 70)),
                ("65세 남, 사망률 0.8배", life("m", 65, 0.8))):
    print(f"  {name}: 마크업 {price / annuity(t, nom) - 1:+6.1%}, "
          f"내재 수익률 {implied(t, price):.2%}")
