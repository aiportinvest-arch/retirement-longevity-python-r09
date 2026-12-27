"""4장: 건강수명을 생존과 '아픈 비율'로 만드는 방식(가상 값).

널리 쓰는 설리번 방식의 뼈대다. 사이트는 이 계산을 하지 않고
발표된 건강수명을 뺄셈에 쓴다.
"""
import math


def life(x):
    S = [1.0]
    for t in range(1, 111 - x):
        q = min(1.0, 0.010 * 1.095 ** (x + t - 66))
        S.append(S[-1] * (1 - q))
    return S


def sick_share(age, shift=0.0):
    """가상의 '건강하지 않은 사람 비율'. 75세에서 40%."""
    return 1 / (1 + math.exp(-(age + shift - 75) / 8))


def split(x, shift=0.0):
    """(기대여명, 건강한 해, 아픈 해). 반년 보정은 양쪽에 나눠 넣는다."""
    S = life(x)
    total = sum(S[1:]) + 0.5
    sick = sum(S[t] * sick_share(x + t, shift) for t in range(1, len(S)))
    sick += 0.5 * sick_share(x, shift)
    return total, total - sick, sick


print("나이   기대여명  건강한 해  아픈 해  아픈 비중")
for x in (0, 40, 65, 80):
    total, well, sick = split(x)
    print(f"{x:3}세  {total:7.1f}  {well:8.1f}  {sick:6.1f}  "
          f"{sick / total:7.0%}")

print("\n'아프다'의 기준을 바꾸면(65세)")
for name, shift in (("좁게(3년 늦게)", -3), ("기본", 0), ("넓게(3년 일찍)", 3)):
    total, well, sick = split(65, shift)
    print(f"  {name}: 건강한 해 {well:4.1f}  아픈 해 {sick:4.1f}")

total, well, _ = split(65)
_, wide_well, _ = split(65, 3)
print(f"\n두 정의를 섞으면: 기대여명 {total:.1f} - 넓은 정의의 건강한 해"
      f" {wide_well:.1f} = {total - wide_well:.1f}")
