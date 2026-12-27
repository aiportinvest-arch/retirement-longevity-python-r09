"""9장: 의료비 자료와 생명표로 M05·M06 의 숫자를 파이썬에서 다시 만든다."""
import json
import math
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch09/out/ 의 출력을 읽는다")
    sys.exit(2)
data = Path(root) / "site" / "data"
q = json.loads((data / "lg_life.json").read_text("utf-8"))["q"]["ko"]["m"]
ko = json.loads((data / "lg_cost.json").read_text("utf-8"))["ko"]
MASK = 0xFFFFFFFF

def rng(seed):
    state = seed

    def draw():
        nonlocal state
        state = (state + 0x6D2B79F5) & MASK
        t = ((state ^ (state >> 15)) * (state | 1)) & MASK
        t ^= (t + ((t ^ (t >> 7)) * (t | 61) & MASK)) & MASK
        return ((t ^ (t >> 14)) & MASK) / 4294967296

    return draw

def base(age):
    """연령군 가운데 나이의 값을 직선으로 잇는다(양 끝은 평평)."""
    xs, ys = ko["mid"], ko["own"]
    if age <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if age <= xs[i]:
            w = (age - xs[i - 1]) / (xs[i] - xs[i - 1])
            return ys[i - 1] + (ys[i] - ys[i - 1]) * w
    return ys[-1]

S = [1.0]
for t in range(1, 110 - 65 + 1):
    S.append(S[-1] * (1 - min(1.0, q[65 + t - 1])))

def med_pv(pi, r=0.02):
    return sum(base(65 + t) * (1 + pi) ** t * S[t] / (1 + r) ** t
               for t in range(1, len(S)))

print("초과 상승률별 의료비 현재가치(M05 표, 만원)")
for p in range(6):
    print(f"  {p}%: {med_pv(p / 100):>7,.0f}")

cum = [0.0]                                    # 나이별 누적 할인 의료비
for t in range(1, len(S)):
    cum.append(cum[-1] + base(65 + t) * 1.01 ** t / 1.02 ** t)
U = rng(21)

def death_t(u):
    return next((t for t in range(1, len(S)) if S[t] <= u), len(S))

a = sorted(cum[min(death_t(U()) - 1, len(cum) - 1)] for _ in range(4000))

def quantile(p):
    i = (len(a) - 1) * p
    lo, hi = math.floor(i), math.ceil(i)
    return a[lo] + (a[hi] - a[lo]) * (i - lo)

print()
print(f"식으로 낸 평균(medPV): {med_pv(0.01):,.0f}만원")
print(f"4,000번 뽑은 평균    : {sum(a) / len(a):,.0f}만원")
print("분위별 준비 금액(M06 표)")
for p in [50, 75, 90, 95, 99]:
    v = quantile(p / 100)
    print(f"  {p}%: {v:>6,.0f}만원  평균의 {v / med_pv(0.01):.2f}배")
