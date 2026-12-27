"""간병비 부채꼴의 식을 다시 쓴 것(가상 가구)."""
import math
import random

S = [1.0]  # 가상 생존: 65세 사망률 0.8%, 해마다 10% 증가
for t in range(45):
    S.append(S[-1] * (1 - min(1, 0.008 * 1.1 ** t)))

def one_path(rnd):
    u = rnd.random()
    death = next((t for t in range(1, 46) if S[t] <= u), 46)
    if rnd.random() >= 0.55:  # 간병 필요 확률
        return 0.0
    a0 = 78 + int(rnd.random() * 11)
    dur = math.ceil(math.log(1 - rnd.random()) / math.log(0.75))
    return sum(1200 * 1.01 ** t / 1.02 ** t for t in range(1, 46)
               if t <= death and a0 <= 65 + t < a0 + min(25, dur))

def quantile(v, p):
    i = (len(v) - 1) * p
    a, b = math.floor(i), math.ceil(i)
    return v[a] + (v[b] - v[a]) * (i - a)

def fan(n, seed):
    rnd = random.Random(seed)
    return sorted(one_path(rnd) for _ in range(n))

v = fan(3000, 1)
print(f"0원 경로 {v.count(0) / len(v):.1%}  평균 {sum(v) / len(v):,.0f}만원")
for p in (0.75, 0.90, 0.99):
    print(f"{p:.0%} 분위 {quantile(v, p):,.0f}만원")
print("경로 수별 90% 분위 (씨앗 20개의 최소~최대)")
for n in (300, 3000, 10000):
    q = [quantile(fan(n, k), 0.90) for k in range(20)]
    print(f"{n:6,d}개  {min(q):6,.0f} ~ {max(q):6,.0f}")
