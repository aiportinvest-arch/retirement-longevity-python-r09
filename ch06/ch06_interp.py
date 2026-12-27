"""6장: 연령군 평균을 선으로 잇고 생애 현재가치를 구한다(가상 값)."""

MID = [62, 67, 72, 77, 82, 90]          # 가상 연령군의 가운데 나이
COST = [50, 62, 75, 90, 105, 120]       # 가상 1인당 본인 의료비(만원)


def lin(xs, ys, a):
    if a <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if a <= xs[i]:
            w = (a - xs[i - 1]) / (xs[i] - xs[i - 1])
            return ys[i - 1] + (ys[i] - ys[i - 1]) * w
    return ys[-1]


def med_pv(m, x, S, pi, r):
    return sum(m(x + t) * (1 + pi) ** t * S[t] / (1 + r) ** t
               for t in range(1, len(S)))


S = [1.0]                                # 가상 생존 벡터
for t in range(1, 46):
    S.append(S[-1] * (1 - min(1.0, 0.010 * 1.095 ** (t - 1))))
m = lambda a: lin(MID, COST, a)

print("보간 결과(만원/년)")
print("  " + "  ".join(f"{a}세 {m(a):.1f}" for a in (65, 70, 75, 80)))
print("  " + "  ".join(f"{a}세 {m(a):.1f}" for a in (85, 90, 95, 100)))

print("\n첫 항: t=1")
term = m(66) * 1.01 * S[1] / 1.02
print(f"  {m(66):.1f} x 1.01 x {S[1]:.3f} / 1.02 = {term:.2f}")

print("\n초과 상승률 pi 와 할인율 r (만원)")
for pi, r in ((0.01, 0.02), (0.03, 0.02), (0.01, 0.05), (0.02, 0.02)):
    print(f"  pi={pi:.0%} r={r:.0%}: {med_pv(m, 65, S, pi, r):7.0f}")
flat = sum(S[1:])
print(f"\n확인: pi=r 이면 {med_pv(lambda a: 10, 65, S, 0.02, 0.02):.1f}"
      f" = 10 x 생존합 {10 * flat:.1f}")
