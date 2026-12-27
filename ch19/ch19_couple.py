"""19장 (a): 가상 생명표로 부부 생존과 '한 명 남은 뒤'를 다시 쓴다."""
import math
import random

def survival(x, level, growth=0.095):
    """가상의 곰퍼츠 생존표. S[t] = x세가 t년 뒤 살아 있을 확률."""
    s = [1.0]
    for t in range(1, 111 - x):
        q = min(1.0, level * math.exp(growth * (x + t - 1 - 65)))
        s.append(s[-1] * (1 - q))
    return s

def death_t(s, u):
    for t in range(1, len(s)):
        if s[t] <= u:
            return t
    return len(s)

def simulate(sa, sb, ratio, pen_ratio, same_draw=False, paths=20000):
    rnd = random.Random(19)
    ruin, years = 0, 0
    for _ in range(paths):
        ua, ub = rnd.random(), rnd.random()
        ta = death_t(sa, ua)
        tb = death_t(sb, ua if same_draw else ub)
        money = 24000.0                      # 가상 자산(만원)
        for t in range(1, max(ta, tb) + 1):
            both = t <= ta and t <= tb
            spend = 2800 * (1 if both else ratio)
            pension = 1500 * (1 if both else pen_ratio)
            money = money * 1.02 - spend + pension
            if money < 0:
                ruin += 1
                break
        years += max(ta, tb)
    return ruin / paths, years / paths

me = survival(65, 0.012)
you = survival(62, 0.006)
both = sum(a * b for a, b in zip(me[1:], you[1:]))
either = sum(1 - (1 - a) * (1 - b) for a, b in zip(me[1:], you[1:]))
print("가상 부부: 나 65세, 배우자 62세")
print(f"둘 다 살아 있는 해 {both:5.1f}년 / 한 명 이상 {either:5.1f}년")
cases = [("나 혼자", me, me, 1.0, 1.0, True),
         ("부부, 지출 67%·연금 70%", me, you, 0.67, 0.70, False),
         ("부부, 둘 다 그대로", me, you, 1.0, 1.0, False),
         ("부부, 난수 하나로 뽑기", me, you, 0.67, 0.70, True)]
for name, a, b, ratio, pen, same in cases:
    p, y = simulate(a, b, ratio, pen, same)
    print(f"{name:<18} 소진 {p:6.1%}  돈이 갈 햇수 {y:5.1f}")
