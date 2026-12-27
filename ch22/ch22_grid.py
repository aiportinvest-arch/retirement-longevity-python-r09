"""22장 (b): 사이트 생명표로 A02 의 9칸과 121칸을 계산한다."""
import json
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch22/out/ 의 출력을 읽는다")
    sys.exit(2)
text = (Path(root) / "site" / "data" / "lg_life.json").read_text("utf-8")
Q = json.loads(text)["q"]["ko"]
X, XS, N = 65, 62, 110 - 62

def life(q, x):
    s = [1.0]
    for t in range(1, N + 1):
        a = x + t - 1
        s.append(s[-1] * (1 - (q[a] if a < len(q) else 1.0)))
    return s

SA, SB = life(Q["m"], X), life(Q["f"], XS)

def factor(a):
    return 1 + (a - 65) * (0.06 if a < 65 else 0.072)

def pv(aa, ab, rho=0.6, pa=120, pb=72, r=0.02):
    ca0, cb0 = 12 * pa * factor(aa), 12 * pb * factor(ab)
    total = 0.0
    for t in range(1, N + 1):
        ca = ca0 if X + t > aa else 0
        cb = cb0 if XS + t > ab else 0
        a, b = SA[t], SB[t]
        v = (a * b * (ca + cb) + a * (1 - b) * max(ca, rho * cb0)
             + b * (1 - a) * max(cb, rho * ca0))
        total += v / (1 + r) ** t
    return total / 10000

ages = (60, 65, 70)
print("행 나, 열 배우자 (억원)   60     65     70")
for a in ages:
    print(f"            나 {a}     "
          + "".join(f"{pv(a, b):6.2f} " for b in ages))
full = sorted(((pv(a, b), a, b) for a in range(60, 71)
               for b in range(60, 71)), reverse=True)
print("121칸 가운데 큰 순 다섯")
for v, a, b in full[:5]:
    print(f"  나 {a} / 배우자 {b}: {v:.3f}억원")
print(f"둘 다 65세 {pv(65, 65):.3f}억원")
print("승계 비율별 9칸의 최적")
for rho in (0.0, 0.4, 0.6, 0.8, 1.0):
    v, a, b = max((pv(a, b, rho), a, b) for a in ages for b in ages)
    gain = (v - pv(65, 65, rho)) * 10000
    print(f"  ρ={rho:.0%}: {a}/{b} {v:.3f}억, 둘 다 정상 대비 +{gain:.0f}만원")
