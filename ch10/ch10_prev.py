"""10장: '나이 a에 간병 중일 확률'을 두 가지 기간 가정으로 센다(가상 입력)."""

NEED = 0.55                  # 평생 한 번은 간병이 필요해질 확률
CENTER, SPREAD = 83, 5       # 시작 나이 78~88세에 고르게

def prevalence(age, mean=None, fixed=None):
    """살아 있는 사람 가운데 age세에 간병 중인 비율."""
    starts = range(CENTER - SPREAD, CENTER + SPREAD + 1)
    total = 0.0
    for a0 in starts:
        k = age - a0             # 시작한 뒤 지난 햇수
        if k < 0:
            continue
        if mean is not None:     # 해마다 1/mean 확률로 끝난다
            total += (1 - 1 / mean) ** k
        elif k < fixed:          # 정한 햇수 동안 이어진다
            total += 1.0
    return NEED * total / len(starts)

print("나이별 간병 중 비율 (필요 55%, 시작 83±5세)")
print("나이   평균 4년 분포   고정 2년   고정 5년   고정 8년")
for age in [75, 78, 80, 83, 85, 88, 90, 95, 100]:
    row = [prevalence(age, mean=4)] + [prevalence(age, fixed=d) for d in (2, 5, 8)]
    print(f"{age:>3}  {row[0]:>12.1%}  " + "".join(f"{v:>10.1%}" for v in row[1:]))

print()
print("모든 나이를 더하면 평균 간병 햇수가 된다(사망이 없다고 둘 때)")
for label, kw in [("평균 4년 분포", {"mean": 4}), ("고정 5년", {"fixed": 5})]:
    total = sum(prevalence(a, **kw) for a in range(60, 140)) / NEED
    print(f"  {label}: {total:.2f}년")
