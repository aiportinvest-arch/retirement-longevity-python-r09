"""1장: 사망확률에서 생존 곡선, 계획 나이, 기대여명을 만든다(가상 생명표)."""
OMEGA = 110

def toy_q(age):
    """가상의 사망확률. 나이가 한 살 늘 때마다 9.5%씩 커진다."""
    return min(1.0, 0.010 * 1.095 ** (age - 65))

def life(q, x, mult=1.0):
    S = [1.0]
    for t in range(1, OMEGA - x + 1):
        death = min(1.0, q(x + t - 1) * mult)
        S.append(S[-1] * (1 - death))
    return S

def plan_age(S, x, p):
    for t in range(1, len(S)):
        if S[t] < p:
            return x + t
    return x + len(S) - 1

def expect(S):
    return sum(S[1:]) + 0.5


S = life(toy_q, 65)
print("가상 생명표, 지금 65세")
print(f"  기대여명 {expect(S):.2f}년 -> 나이로 {65 + expect(S):.1f}세")
print("\n기준 확률을 바꾸면")
prev = None
for p in (0.30, 0.20, 0.10, 0.05, 0.025):
    a = plan_age(S, 65, p)
    step = "" if prev is None else f"  (+{a - prev}년)"
    print(f"  {p * 100:5.1f}%  {a}세{step}")
    prev = a
