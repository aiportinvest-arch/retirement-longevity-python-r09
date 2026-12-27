"""11장: '설정 평균 4년'과 '실제로 받는 평균'이 왜 다른지 가상 모형으로 본다."""
import math
import random

MEAN, CAP_YEARS = 4, 25

def duration(u):
    """균등 난수 u 를 기하분포의 햇수로 바꾼다(25년에서 자름)."""
    return min(CAP_YEARS, math.ceil(math.log(1 - u) / math.log(1 - 1 / MEAN)))

rand = random.Random(5)
draws = [duration(rand.random()) for _ in range(100000)]
print("기하분포(평균 4년)에서 뽑은 햇수 10만 개")
print(f"  평균 {sum(draws) / len(draws):.2f}년, "
      f"5년 이상 {sum(d >= 5 for d in draws) / len(draws):.1%}")
for k in range(1, 7):
    exact = (1 / MEAN) * (1 - 1 / MEAN) ** (k - 1)
    seen = sum(d == k for d in draws) / len(draws)
    print(f"  {k}년: 식 {exact:.1%}   표본 {seen:.1%}")

print()
print("간병 중에 사망할 수 있다면(해마다 같은 사망 확률, 가상)")
print("연 사망 확률   실제 평균   5년 이상")
for hazard in [0.0, 0.05, 0.10, 0.20]:
    rand = random.Random(5)
    lived = []
    for _ in range(100000):
        want = duration(rand.random())
        got = 0
        for _year in range(want):
            got += 1
            if rand.random() < hazard:
                break
        lived.append(got)
    share = sum(y >= 5 for y in lived) / len(lived)
    print(f"{hazard:>10.0%}{sum(lived) / len(lived):>12.2f}년{share:>9.1%}")
