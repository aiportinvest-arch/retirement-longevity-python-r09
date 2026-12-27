"""간병 방식별 현재가치와 담보 연금의 대출 잔액을 다시 쓴다(가상 입력).

표준 라이브러리만 쓴다. 모든 값은 설명용 가정이다.
"""

R, PI = 0.02, 0.01          # 실질 할인율, 의료·간병 초과 상승률
T0, YEARS = 18, 5           # 65세에서 83세까지 18년, 간병 5년


def own_share(total, limit, rate):
    """재가 내 부담: 한도 안은 본인부담률, 넘는 몫은 전액."""
    return min(total, limit) * rate + max(0, total - limit)


def pv(monthly, once=0.0, years=YEARS):
    s = once / (1 + R) ** T0
    for k in range(years):
        t = T0 + k
        s += 12 * monthly * (1 + PI) ** t / (1 + R) ** t
    return s


def loan(draw, rate, t):
    """해마다 draw 를 받고 이자가 rate 로 쌓인 t 년 뒤 잔액."""
    b = 0.0
    for _ in range(t):
        b = b * (1 + rate) + draw
    return b


own = own_share(250, 180, 0.15)
print(f"재가 내 부담 {own:.1f}만원/월 (27 + 70)")
items = [("재가", pv(own)), ("시설", pv(53.5)),
         ("가족과 동거", pv(60, 500))]
for name, v in items:
    print(f"  {name}: 현재가치 {v:,.0f}만원")
gap = max(v for _, v in items) - min(v for _, v in items)
print(f"가장 큰 차이 {gap:,.0f}만원")

print("한도를 넘는 총비용이 오를 때 내 부담(만원/월)")
for total in (150, 180, 250, 300):
    print(f"  총비용 {total}: {own_share(total, 180, 0.15):.1f}")

print("담보 연금: 집값 40,000, 해마다 1,600, 이자 연 4%(가정)")
for t in (10, 17, 18, 25, 30):
    b = loan(1600, 0.04, t)
    mark = "집값 초과" if b > 40000 else ""
    print(f"  {t:2d}년 뒤 잔액 {b:8,.0f}  {mark}")
