"""돌봄 손실과 세 가지 준비 방법(가상 입력)."""
import math

# 돌보는 사람의 생존: 50세에서 해마다 0.2%씩 줄어드는 가상 곡선
S = [0.998 ** t for t in range(61)]

def care_loss(w, g, r, t0, dur):
    years = range(t0 + 1, t0 + dur + 1)
    return sum(w * (1 + g) ** t * S[t] / (1 + r) ** t for t in years)

lost = 5000 * 0.40  # 연 소득 5,000만원의 40%
loss = care_loss(lost, 0.01, 0.02, t0=18, dur=4)
print(f"소득 손실 {loss:,.0f}  연금 감소 {0.15 * loss:,.0f}"
      f"  합계 {1.15 * loss:,.0f}")

# 간병비 현재가치 100명: 0원 63명, 2천 20명, 4천 12명, 8천 5명
pv = [0] * 63 + [2000] * 20 + [4000] * 12 + [8000] * 5

def q90(values):
    v = sorted(values)
    i = (len(v) - 1) * 0.9
    a = int(i)
    return v[a] + (v[a + 1] - v[a]) * (i - a)

def compare(premium_pv, fv):
    plans = {"자가": lambda s: s,
             "보험": lambda s: 0.4 * s + premium_pv,
             "가족": lambda s: 0.5 * s + 0.5 * s * fv}
    print(f"\n보험료 현재가치 {premium_pv:,}, 시간 가치 {fv:.0%}")
    print("방법      평균   90%분위  자가보다 싼 비율")
    for name, f in plans.items():
        cost = [f(s) for s in pv]
        cheap = sum(c < s - 1e-9 for c, s in zip(cost, pv)) / len(pv)
        print(f"{name}  {sum(cost) / 100:8,.0f}{q90(cost):10,.0f}"
              f"{cheap:10.0%}")

compare(900, 0.5)
compare(900, 0.2)
compare(1800, 0.5)
