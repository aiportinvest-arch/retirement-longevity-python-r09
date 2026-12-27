"""지속 가능한 지출의 이분 탐색(가상 가구)."""
import math
import random

def make_paths(n, seed=11, years=45):
    """수명과 수익을 미리 뽑아 둔다(같은 난수)."""
    rnd = random.Random(seed)
    s2 = math.log(1 + (0.11 / 1.03) ** 2)
    m0, s1 = math.log(1.03) - s2 / 2, math.sqrt(s2)
    paths = []
    for _ in range(n):
        life = min(years, int(rnd.gammavariate(6, 3.3)) + 1)
        g = [math.exp(rnd.gauss(m0, s1)) for _ in range(years)]
        paths.append((life, g))
    return paths

def ruin(paths, spend, b0=30000):
    bad = 0
    for life, g in paths:
        b = b0
        for t in range(life):
            b = b * g[t] - spend
            if b < 0:
                bad += 1
                break
    return bad / len(paths)

def sustain(paths, target, hi=15000.0, show=False):
    lo = 0.0
    for k in range(24):
        m = (lo + hi) / 2
        ok = ruin(paths, m) <= 1 - target + 1e-12
        if show and k < 6:
            print(f"  {k + 1}회  시험 {m:8,.1f}  {'가능' if ok else '초과'}")
        lo, hi = (m, hi) if ok else (lo, m)
    return lo

p = make_paths(1000)
print("90% 목표의 처음 여섯 번")
sustain(p, 0.9, show=True)
print("목표   연 지출(만원)  그 지출의 소진 확률")
for t in (0.7, 0.8, 0.9, 0.95, 0.99):
    s = sustain(p, t)
    print(f"{t:.0%} {s:12,.1f}{ruin(p, s):16.1%}")
grid = [ruin(p, s) for s in range(500, 4001, 100)]
print("지출을 늘리면 소진 확률이 줄지 않는가:", grid == sorted(grid))
q = [sustain(make_paths(1000, k), 0.9) for k in range(10)]
print(f"씨앗 10개의 90% 한도: {min(q):,.0f} ~ {max(q):,.0f}")
