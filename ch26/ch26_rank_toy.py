"""선택지 순위와 '같은 난수' 를 작은 모형으로 다시 쓴다(가상 입력)."""
import math
import random

B0, SPEND, PENSION, YEARS, PATHS = 1000.0, 70.0, 20.0, 25, 2000


def draws(seed):
    r = random.Random(seed)
    return [[r.gauss(0, 1) for _ in range(YEARS)] for _ in range(PATHS)]


def ruin(z, mu=0.03, sigma=0.11, spend=SPEND, b0=B0, rule=0.0):
    s2 = math.log(1 + (sigma / (1 + mu)) ** 2)
    m0 = math.log(1 + mu) - s2 / 2
    count = 0
    for path in z:
        b = b0
        for x in path:
            cost = spend * (1 - rule) if b < 0.7 * b0 else spend
            b = b * math.exp(m0 + math.sqrt(s2) * x) - cost + PENSION
            if b < 0:
                count += 1
                break
    return count / PATHS


CHOICES = [("지출 5% 줄이기", {"spend": SPEND * 0.95}),
           ("자산 8% 늘리기", {"b0": B0 * 1.08}),
           ("지출 조절 10%", {"rule": 0.10}),
           ("수익 +0.5%p", {"mu": 0.035})]

z = draws(1)
base = ruin(z)
print(f"기본 소진 확률 {base:.2%}")
ranked = sorted(((n, base - ruin(z, **kw)) for n, kw in CHOICES),
                key=lambda x: -x[1])
for i, (name, d) in enumerate(ranked, 1):
    print(f"  {i}위 {name}: {d * 100:.2f}%p")

print("첫 선택지(지출 5%)의 폭을 씨앗 다섯 개로 다시 재면(%p)")
same, fresh = [], []
for s in range(2, 7):
    a, b = draws(s), draws(100 + s)
    same.append((ruin(a) - ruin(a, spend=SPEND * 0.95)) * 100)
    fresh.append((ruin(a) - ruin(b, spend=SPEND * 0.95)) * 100)
print("  같은 난수:", " ".join(f"{v:5.2f}" for v in same))
print("  새 난수  :", " ".join(f"{v:5.2f}" for v in fresh))
