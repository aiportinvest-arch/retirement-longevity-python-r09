"""기대여명을 다시 쓰고 비교할 때의 함정을 본다(가상 생명표)."""
import math


def table(a, b, ages=111):
    """곰페르츠 모양의 가상 사망확률. 마지막 나이에서는 1."""
    q = [min(1.0, a * math.exp(b * x)) for x in range(ages)]
    q[-1] = 1.0
    return q


def life(q, x, mult=1.0):
    s = [1.0]
    for age in range(x, 110):
        s.append(s[-1] * (1 - min(1.0, q[age] * mult)))
    return s


def expect(s):
    return sum(s[1:]) + 0.5


A = table(0.00003, 0.097)       # 가상 나라 A
B = table(0.00020, 0.080)       # 가상 나라 B

for x in (0, 65):
    a, b = expect(life(A, x)), expect(life(B, x))
    print(f"{x:2d}세 기대여명  A {a:5.1f}  B {b:5.1f}  차이 {a - b:4.1f}")

print("B 에만 건강 배율을 곱하면(65세)")
for name, m in (("좋음", 0.8), ("보통", 1.0), ("나쁨", 1.35)):
    print(f"  {name} {m}: {expect(life(B, 65, m)):5.1f}")

e0 = expect(life(A, 0))
print(f"A 의 출생 시 기대수명 {e0:.1f}")
for label, healthy in (("정의 1", 65.0), ("정의 2", 72.0)):
    print(f"  건강수명 {label} {healthy:.1f} -> 차이 {e0 - healthy:.1f}년")
