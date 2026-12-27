"""24장 (a): 가상 견적 하나를 가상 생명표로 점검한다."""
import math

def annuity(s, r):
    return sum(s[t] / (1 + r) ** t for t in range(1, len(s)))

def gompertz(x, level=0.01, growth=0.1):
    s = [1.0]
    for t in range(1, 111 - x):
        q = min(1.0, level * math.exp(growth * (x + t - 1 - 65)))
        s.append(s[-1] * (1 - q))
    return s

def implied(s, price, lo=-0.05, hi=0.25):
    """공정가가 price 가 되는 할인율. 범위 밖이면 None."""
    if not annuity(s, lo) >= price >= annuity(s, hi):
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        if annuity(s, mid) > price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

s = gompertz(65)
lump, rate = 10000, 0.072             # 가상 견적
price = 1 / rate
real, inflation = 0.02, 0.025
nominal = (1 + real) * (1 + inflation) - 1
print(f"일시금 {lump}만원, 연 {lump * rate:.0f}만원 -> 가격 {price:.2f}")
for name, r in (("명목", nominal), ("실질", real)):
    fair = annuity(s, r)
    print(f"{name} 할인율 {r:.3%}: 공정가 {fair:.2f}, "
          f"마크업 {price / fair - 1:+.1%}")
print(f"내재 수익률 {implied(s, price):.3%}")
for bad in (0.03, 0.20):
    got = implied(s, 1 / bad)
    text = "표시 없음" if got is None else f"{got:.2%}"
    print(f"지급률 {bad:.0%} 견적의 내재 수익률: {text}")
print("이분법: 반복 뒤 남는 구간 폭")
for n in (10, 20, 40, 60):
    print(f"  {n:>2}번  {0.30 / 2 ** n:.1e}")
