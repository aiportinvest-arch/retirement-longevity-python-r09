"""손으로 풀 수 있는 검산 예제를 다시 쓴다(가상 입력)."""
import math


def annuity(s, r):
    return sum(s[t] / (1 + r) ** t for t in range(1, len(s)))


def years_left(b, w, r):
    return -math.log(1 - r * b / w) / math.log(1 + r)


def first_negative(b, w, r):
    t = 0
    while b >= 0:
        b = b * (1 + r) - w
        t += 1
    return t


checks = []


def check(name, got, want, tol=1e-9):
    ok = abs(got - want) <= tol
    checks.append(ok)
    print(f"{'통과' if ok else '실패'}  {name}: {got:.4f}")


s95 = [0.95 ** t for t in range(4000)]
check("공정가(생존 0.95, 3%)", annuity(s95, 0.03), 11.875, 1e-6)
check("  닫힌 식 p/(1+r-p)", 0.95 / (1.03 - 0.95), 11.875)
check("소진 햇수(500, 30, 3%)", years_left(500, 30, 0.03), 23.45, 0.005)
check("결정 경로의 첫 음수 해", first_negative(500, 30, 0.03), 24)
pv = sum(10 * 1.03 ** t / 1.03 ** t for t in range(1, 21))
check("의료비 현재가치(물가=할인율)", pv, 200)
check("SSA 62세(60개월 일찍)", 1 - (36 * 5 / 900 + 24 * 5 / 1200), 0.7)
check("SSA 70세", 1 + 3 * 0.08, 1.24)
check("손익분기 62세 대 67세",
      (1.0 * 67 - 0.7 * 62) / (1.0 - 0.7), 78.6667, 1e-3)
check("손익분기 67세 대 70세",
      (1.24 * 70 - 1.0 * 67) / (1.24 - 1.0), 82.5)

print("변동 0, 65세, 잔액 500, 지출 30, 수익 3%")
dry = 65 + first_negative(500, 30, 0.03)
for death in (100, 89, 88, 80):
    hit = dry <= death
    print(f"  사망 {death:3d}세 고정: 소진 {'있음' if hit else '없음'}"
          f"{f' ({dry}세)' if hit else ''}")
print(f"{sum(checks)}/{len(checks)} 통과")
