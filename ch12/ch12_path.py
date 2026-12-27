"""12장: 재가·시설 햇수 조합의 비용을 가상 입력으로 모두 계산한다."""

HOME, FACILITY = 100.0, 53.5        # 월 내 부담(만원)
PI, R = 0.01, 0.02                  # 의료비 초과 상승률, 할인율
WAIT = 18                           # 65세에서 83세까지 남은 햇수

def path(home_years, facility_years, home_first=True):
    a = [HOME * 12] * home_years
    b = [FACILITY * 12] * facility_years
    return a + b if home_first else b + a

def present(cost):
    """시작 시점부터 해마다 물가를 올리고 오늘로 할인한다."""
    return sum(c * (1 + PI) ** (WAIT + k) / (1 + R) ** (WAIT + k)
               for k, c in enumerate(cost))

print("현재가치(만원): 가로 = 시설 햇수, 세로 = 재가 햇수")
print("재가\\시설 " + "".join(f"{f:>8}" for f in range(5)))
for h in range(5):
    print(f"{h:>6}   " + "".join(f"{present(path(h, f)):>8,.0f}" for f in range(5)))

print()
print("순서만 바꾸면(재가 2년·시설 2년)")
for label, first in [("재가 먼저", True), ("시설 먼저", False)]:
    c = path(2, 2, first)
    print(f"  {label}: 총액 {sum(c):,.0f}만원, 현재가치 {present(c):,.1f}만원")

print()
print("시작 나이에 따른 재가 2년+시설 2년의 현재가치")
for start in [78, 83, 88]:
    WAIT = start - 65
    print(f"  {start}세 시작: {present(path(2, 2)):,.0f}만원")
