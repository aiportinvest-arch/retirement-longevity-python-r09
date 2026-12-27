"""20장 (a): 지출 조절 규칙을 가상의 수익률 순서에 손으로 걸어 본다."""

START = 30000.0       # 가상 자산(만원)
SPEND = 2400.0        # 가상 연 지출
PENSION = 600.0       # 가상 연 연금
RETURNS = [-0.15, -0.08, 0.02, 0.10, 0.12, 0.06] + [0.03] * 30

def run(trig=None, cut=0.0, returns=RETURNS):
    """잔액이 trig*START 아래인 해에는 지출을 (1-cut) 배로 한다."""
    money, hit, spent, log = START, 0, 0.0, []
    for year, ret in enumerate(returns, 1):
        spend = SPEND
        if trig is not None and money < trig * START:
            spend *= 1 - cut
            hit += 1
        spent += spend
        money = money * (1 + ret) - spend + PENSION
        log.append((year, ret, spend, money))
        if money < 0:
            return year, hit, spent, log
    return None, hit, spent, log

base = run()
rule = run(0.7, 0.2)
print("해  수익률   규칙 없음: 지출  잔액    규칙: 지출  잔액")
for a, b in zip(base[3][:8], rule[3][:8]):
    print(f"{a[0]:>2} {a[1]:+6.0%}        {a[2]:6.0f} {a[3]:7.0f}"
          f"      {b[2]:6.0f} {b[3]:7.0f}")
print()
for name, r in (("규칙 없음", base), ("70% 아래 20% 줄임", rule)):
    end = f"{r[0]}년째 바닥" if r[0] else "36년 버팀"
    print(f"{name:<16} {end:<10} 줄인 해 {r[1]:>2}  "
          f"끝까지 쓴 돈 {r[2]:7.0f}")

flipped = RETURNS[::-1]
print("\n같은 수익률을 거꾸로 놓으면")
for name, r in (("규칙 없음", run(returns=flipped)),
                ("70% 아래 20% 줄임", run(0.7, 0.2, flipped))):
    end = f"{r[0]}년째 바닥" if r[0] else "36년 버팀"
    print(f"{name:<16} {end:<10} 줄인 해 {r[1]:>2}")
