"""9장: '평균'과 '열에 아홉' 준비 금액을 가상 의료비로 다시 센다."""
import random

START, END = 65, 100

def cost(age):
    """가상의 연 의료비(만원): 65세 60만원에서 해마다 3% 오른다."""
    return 60 * 1.03 ** (age - START)

def death_year(rand):
    """가상 생존: 해마다 사망 확률이 1.5%에서 시작해 9%씩 커진다."""
    for t in range(1, END - START + 1):
        if rand.random() < 0.015 * 1.09 ** (t - 1):
            return t
    return END - START

def quantile(sorted_values, p):
    i = (len(sorted_values) - 1) * p
    lo = int(i)
    hi = min(lo + 1, len(sorted_values) - 1)
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (i - lo)

def present_values(rate, n=20000, seed=7):
    cum = [0.0]
    for t in range(1, END - START + 1):
        cum.append(cum[-1] + cost(START + t) / (1 + rate) ** t)
    rand = random.Random(seed)
    return sorted(cum[death_year(rand) - 1] for _ in range(n))

print("가상 의료비·가상 생존, 경로 20,000개 (단위 만원)")
print(f"{'할인율':<6}{'평균':>8}{'중앙값':>9}{'75%':>8}{'90%':>8}{'99%':>8}")
for r in [0.0, 0.02, 0.04]:
    a = present_values(r)
    mean = sum(a) / len(a)
    qs = [quantile(a, p) for p in (0.5, 0.75, 0.9, 0.99)]
    print(f"{r:<9.0%}{mean:>8.0f}" + "".join(f"{v:>9.0f}" for v in qs))

a = present_values(0.02)
mean = sum(a) / len(a)
short = sum(1 for v in a if v > mean) / len(a)
print()
print(f"평균 금액만 준비하면 모자라는 경로: {short:.1%}")
print(f"90% 금액은 평균의 {quantile(a, 0.9) / mean:.2f}배")
