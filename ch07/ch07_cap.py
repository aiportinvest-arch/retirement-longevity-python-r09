"""7장: 본인부담 상한과 첫 해 보험료를 표준 라이브러리로 다시 쓴다(가상 입력)."""

# 소득 분위 1~10의 연 상한(만원). 화면 M02의 표와 같은 값이다.
CAP = [90, 112, 112, 173, 173, 326, 326, 446, 536, 843]
# 장기요양보험료율(2026, 화면이 밝힌 값)
LTC_RATE = 0.009448

def split(cost, decile):
    """한 해 본인부담 총액을 (내 몫, 돌려받는 몫)으로 나눈다."""
    own = min(cost, CAP[decile - 1])
    return own, cost - own

def premium(pay, health_rate, share=0.5):
    """월 보수(만원)와 건강보험료율(%)에서 한 해 보험료를 센다."""
    return 12 * pay * (health_rate / 100 + LTC_RATE) * share

costs = [100, 300, 600, 1200]
print("[내 몫 / 돌려받는 몫, 만원]")
print("분위  상한 " + "".join(f"{'총액 ' + str(c):>8}" for c in costs))
for d in [1, 3, 5, 7, 8, 9, 10]:
    cells = "".join(f"{'%d/%d' % split(c, d):>10}" for c in costs)
    print(f"{d:>3}  {CAP[d - 1]:>4}{cells}")

print()
print("[비용이 2배가 될 때 내 몫, 총액 600만원 기준]")
for d in [5, 10]:
    one, two = split(600, d)[0], split(1200, d)[0]
    print(f"분위 {d:>2}: {one}만원 -> {two}만원")

print()
print("[첫 해 보험료(만원), 건강보험료율 7.19%]")
print(" 월 보수   절반 부담(직장)   전액 부담(가정)")
for pay in [200, 400, 800]:
    half = premium(pay, 7.19)
    full = premium(pay, 7.19, share=1.0)
    print(f"{pay:>6}   {half:>13.1f}   {full:>13.1f}")

print()
base = premium(400, 7.19)
print(f"월 400만원의 첫 해 보험료: {base:.2f}만원")
print(f"  그 가운데 건강보험: {12 * 400 * 7.19 / 200:.2f}만원")
print(f"  그 가운데 장기요양: {12 * 400 * LTC_RATE / 2:.2f}만원")
