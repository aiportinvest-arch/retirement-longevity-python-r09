"""결정 경로, 닫힌 식, 이분 탐색(가상 가구: 만원)."""
import math

def path(b0, w, r, n):
    p = [b0]
    for t in range(1, n + 1):
        p.append(p[-1] * (1 + r) - w(t))
    return p

def run_out(p, x):
    for t in range(1, len(p)):
        if p[t] < 0:  # 두 해 사이를 곧은 선으로
            return x + t - 1 + p[t - 1] / (p[t - 1] - p[t])
    return None

def closed_years(b, w, r):
    if w <= r * b:
        return math.inf
    return -math.log(1 - r * b / w) / math.log(1 + r)

print(f"잔액 500, 인출 30, 3%: {closed_years(500, 30, 0.03):.2f}년")
p = path(500, lambda t: 30, 0.03, 40)
print(f"  한 해씩 쌓으면 {run_out(p, 0):.2f}년")

# 가상 가구: 65세, 자산 3억, 연 인출 2,000 → 해마다 1% 증가
b0, x = 30000, 65
spend = lambda s: (lambda t: s * 1.01 ** t)
for r in (0.03, 0.01):
    age = run_out(path(b0, spend(2000), r, 45), x)
    print(f"수익 {r:.0%}: 소진 {'없음' if age is None else f'{age:.1f}세'}")

def max_spend(r, last_age=100):
    lo, hi = 0.0, float(b0)
    for _ in range(40):
        m = (lo + hi) / 2
        ok = min(path(b0, spend(m), r, last_age - x)) >= 0
        lo, hi = (m, hi) if ok else (lo, m)
    return lo

def need(s, r, last_age=100):
    pv = sum(spend(s)(t) / (1 + r) ** t
             for t in range(1, last_age - x + 1))
    return pv

m = max_spend(0.03)
print(f"100세까지 최대 인출 {m:,.1f}만원/년")
print(f"그 인출의 현재가치 {need(m, 0.03):,.1f}만원 (자산 {b0:,})")
print(f"2,000 인출에 필요한 자산 {need(2000, 0.03):,.0f}만원")
