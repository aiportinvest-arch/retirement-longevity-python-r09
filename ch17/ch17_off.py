"""하나씩 끄기와 샤플리 배분(가상 가구)."""
import itertools
import math
import random

NAMES = ("수명", "시장", "의료비", "간병")

def ruin(off, n=4000):
    rnd = random.Random(7)  # 조합마다 같은 난수
    s2 = math.log(1 + (0.11 / 1.03) ** 2)
    m0, s1 = math.log(1.03) - s2 / 2, math.sqrt(s2)
    bad = 0
    for _ in range(n):
        life = min(45, int(rnd.gammavariate(6, 3.3)) + 1)
        care_at = 15 + int(rnd.random() * 11)
        has_care = rnd.random() < 0.5
        z = [rnd.gauss(0, 1) for _ in range(45)]
        if "수명" in off:
            life = 20
        b = 40000
        for t in range(1, life + 1):
            g = 0.03 if "시장" in off else math.exp(m0 + s1 * z[t - 1]) - 1
            cost = 1700
            if "의료비" not in off:
                cost += 70 * 1.02 ** t
            if "간병" not in off and has_care and 0 <= t - care_at < 4:
                cost += 1200
            b = b * (1 + g) - cost
            if b < 0:
                bad += 1
                break
    return bad / n

table = {frozenset(c): ruin(c) for k in range(5)
         for c in itertools.combinations(NAMES, k)}
base = table[frozenset()]
print(f"기본 소진 확률 {base:.1%}")
print("요인      하나만 끔   샤플리")
total_one = total_sh = 0.0
for name in NAMES:
    one = base - table[frozenset([name])]
    rest = [x for x in NAMES if x != name]
    sh = 0.0
    for k in range(4):
        w = math.factorial(k) * math.factorial(3 - k) / 24
        for c in itertools.combinations(rest, k):
            sh += w * (table[frozenset(c)] - table[frozenset(c) | {name}])
    total_one += one
    total_sh += sh
    print(f"{name:<5}{one * 100:10.1f}{sh * 100:10.1f}  %p")
print(f"합계 {total_one * 100:10.1f}{total_sh * 100:10.1f}  %p")
print(f"모두 끄면 {table[frozenset(NAMES)]:.1%}")
