"""몬테카를로의 뼈대: 로그정규 수익과 소진 확률(가상 가구)."""
import math
import random

def params(mean, sigma):
    s2 = math.log(1 + (sigma / (1 + mean)) ** 2)
    return math.log(1 + mean) - s2 / 2, math.sqrt(s2)

m0, s1 = params(0.03, 0.11)
rnd = random.Random(1)
draws = [math.exp(rnd.gauss(m0, s1)) - 1 for _ in range(200000)]
avg = sum(draws) / len(draws)
med = sorted(draws)[len(draws) // 2]
print(f"m0 {m0:.5f}  s1 {s1:.5f}")
print(f"평균 수익 {avg:.2%}  중앙값 {med:.2%}")

def one(rnd, sigma, spend=1600):
    mu, s = params(0.03, sigma)
    life = min(45, int(rnd.gammavariate(6, 3.3)) + 1)  # 가상 수명
    b, first10 = 30000, 0.0
    for t in range(1, life + 1):
        g = rnd.gauss(mu, s)
        if t <= 10:
            first10 += g
        b = b * math.exp(g) - spend
        if b < 0:
            return t, first10
    return None, first10

def ruin(sigma, seed, n=2000):
    rnd = random.Random(seed)
    res = [one(rnd, sigma) for _ in range(n)]
    bad = [f for t, f in res if t is not None]
    return len(bad) / n, res

for sg in (0.0, 0.05, 0.11, 0.16):
    print(f"변동성 {sg:4.0%}  소진 확률 {ruin(sg, 7)[0]:6.1%}")
p = [ruin(0.11, k)[0] for k in range(20)]
se = math.sqrt(p[0] * (1 - p[0]) / 2000)
print(f"씨앗 20개: {min(p):.1%} ~ {max(p):.1%}  이론 표준오차 {se:.2%}")
p0, res = ruin(0.11, 7)
for name, group in (("소진", [r for r in res if r[0]]),
                    ("전체", res)):
    mean10 = sum(f for _, f in group) / len(group) / 10
    print(f"{name} 첫 10년 로그수익 연평균 {mean10:+.2%}")
