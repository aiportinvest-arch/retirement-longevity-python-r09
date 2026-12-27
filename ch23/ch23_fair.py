"""23장 (a): 종신연금 공정가를 다시 쓰고 장수 이전분을 손으로 본다."""
import math

def annuity(s, r):
    return sum(s[t] / (1 + r) ** t for t in range(1, len(s)))

# 시험 값: 해마다 생존 0.95, 할인 3%
s95 = [0.95 ** t for t in range(4000)]
ratio = 0.95 / 1.03
print(f"생존 0.95, 3%: 합 {annuity(s95, 0.03):.3f}"
      f"  등비급수 {ratio / (1 - ratio):.3f}")

def gompertz(x, level=0.01, growth=0.1):
    s = [1.0]
    for t in range(1, 111 - x):
        q = min(1.0, level * math.exp(growth * (x + t - 1 - 65)))
        s.append(s[-1] * (1 - q))
    return s

s = gompertz(65)
fair = annuity(s, 0.02)
lump = 20000.0                      # 가상 목돈(만원)
income = lump / fair
print(f"가상 생명표 65세: 공정가 {fair:.2f}, 연 {income:.0f}만원")

def left(ages, r=0.02):
    """같은 돈을 스스로 꺼낼 때 ages 년 뒤 남는 돈."""
    money = lump
    for _ in range(ages):
        money = money * (1 + r) - income
    return money

print("햇수  살아 있을 확률  스스로 꺼낸 잔액  연금 누적")
for y in (5, 10, 15, 20, 25, 30):
    print(f"{y:>3}      {s[y]:6.1%}        {left(y):8.0f}"
          f"      {income * y:7.0f}")
years = next(t for t in range(1, 60) if left(t) < 0)
print(f"{years}년째에 바닥난다. 그때까지 살 확률 {s[years]:.1%}")
