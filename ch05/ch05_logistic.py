"""5장: 두 점에 로지스틱 곡선을 맞춘다(가상의 점과 가상의 생존)."""
import math


def fit(a1, p1, a2, p2):
    """(나이, 유병률) 두 점을 지나는 로지스틱 곡선 P(a)."""
    lg = lambda p: math.log(p / (1 - p))
    b = (lg(p2) - lg(p1)) / (a2 - a1)
    a0 = lg(p1) - b * a1
    return lambda a: 1 / (1 + math.exp(-(a0 + b * a))), a0, b


def life(x):
    S = [1.0]
    for t in range(1, 111 - x):
        q = min(1.0, 0.010 * 1.095 ** (x + t - 66))
        S.append(S[-1] * (1 - q))
    return S


def burden(P, S, x):
    years = sum(S[t] * P(x + t) for t in range(1, len(S)))
    death = sum((S[t - 1] - S[t]) * P(x + t) for t in range(1, len(S)))
    return years, death


S = life(65)
P, a0, b = fit(75, 0.10, 88, 0.25)   # 가상의 두 점
print(f"a0={a0:.3f}  b={b:.4f}  -> 오즈는 한 살마다 {math.exp(b):.3f}배")
for a in (65, 75, 88, 95, 105):
    print(f"  {a:3}세  {P(a):6.1%}")
years, death = burden(P, S, 65)
print(f"치매로 보내는 해 {years:.2f}  사망 때 치매 {death:.1%}")

print("\n점의 값은 같고 놓는 나이만 바꾸면")
for a1, a2 in ((72, 90), (75, 88), (78, 86)):
    Q, _, _ = fit(a1, 0.10, a2, 0.25)
    y, d = burden(Q, S, 65)
    print(f"  ({a1}, {a2}): 65세 {Q(65):5.1%}  100세 {Q(100):5.1%}"
          f"  해 {y:.2f}  사망 때 {d:.0%}")
