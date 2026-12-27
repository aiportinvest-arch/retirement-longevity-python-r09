"""3장: 수명 개선 비율 g가 곡선과 계획 나이를 어떻게 움직이는가(가상 표)."""


def life(x, g=0.0):
    """가상 사망확률(65세 1%, 한 살마다 9.5% 증가)에 (1-g)^(t-1)을 곱한다."""
    S = [1.0]
    for t in range(1, 110 - x + 1):
        q = min(1.0, 0.010 * 1.095 ** (x + t - 66))
        S.append(S[-1] * (1 - min(1.0, q * (1 - g) ** (t - 1))))
    return S


def plan_age(S, x, p=0.1):
    return next((x + t for t in range(1, len(S)) if S[t] < p), x + len(S) - 1)


def expect(S):
    return sum(S[1:]) + 0.5


print("t년째 곱해지는 값 (1-g)^(t-1)")
for g in (0.01, 0.02):
    row = "  ".join(f"t={t}: {(1 - g) ** (t - 1):.3f}" for t in (1, 10, 30))
    print(f"  g={g:.0%}  {row}")

print("\n시나리오  계획 나이  기대여명  90세 생존")
for name, g in (("개선 없음", 0.0), ("g=1%", 0.01), ("g=2%", 0.02)):
    S = life(65, g)
    print(f"  {name:6}  {plan_age(S, 65)}세      {expect(S):5.2f}년"
          f"   {S[25] * 100:4.1f}%")

print("\n계획 나이가 한 해씩 늘어나는 g의 문턱(0.01%p 간격)")
last = plan_age(life(65), 65)
for k in range(1, 401):
    a = plan_age(life(65, k / 10000), 65)
    if a != last:
        print(f"  g={k / 100:4.2f}% 부터 {a}세")
        last = a
