"""8장: 공통 난수가 작은 차이를 어떻게 살리는지 가상 모형으로 본다."""
import random
import statistics

YEARS, PATHS = 30, 1000

def draw(seed):
    """경로마다 30년 치 (수익률, 사망 여부 난수)를 미리 뽑아 둔다."""
    r = random.Random(seed)
    return [[(r.gauss(0.03, 0.11), r.random()) for _ in range(YEARS)]
            for _ in range(PATHS)]

def ruin_rate(draws, shock):
    """가상 가계: 자산 5억, 해마다 2,000만원 인출, 10년째에 shock 만원."""
    ruined = 0
    for path in draws:
        bal = 50000.0
        for year, (ret, u) in enumerate(path, start=1):
            if u < 0.004 * 1.1 ** year:      # 가상의 사망 확률
                break
            bal = bal * (1 + ret) - 2000 - (shock if year == 10 else 0)
            if bal < 0:
                ruined += 1
                break
    return ruined / PATHS

common, separate = [], []
for k in range(40):
    a = draw(1000 + k)
    base = ruin_rate(a, 0)
    common.append(ruin_rate(a, 800) - base)              # 같은 난수
    separate.append(ruin_rate(draw(5000 + k), 800) - base)  # 다른 난수

print(f"가상 모형, 경로 {PATHS:,}개, 40번 되풀이, 충격 800만원")
print(f"{'방식':<8}{'차이 평균':>10}{'표준편차':>10}{'최소':>9}{'최대':>9}")
for name, xs in [("같은 난수", common), ("다른 난수", separate)]:
    print(f"{name:<8}{statistics.mean(xs) * 100:>+9.2f}%p"
          f"{statistics.stdev(xs) * 100:>8.2f}%p"
          f"{min(xs) * 100:>+8.2f}{max(xs) * 100:>+8.2f}")
neg = sum(1 for x in separate if x < 0)
print()
print(f"다른 난수에서 '병이 오면 소진이 줄었다'고 나온 횟수: {neg}/40")
print(f"같은 난수에서 그런 횟수: {sum(1 for x in common if x < 0)}/40")
