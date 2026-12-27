"""22장 (a): 부부 세 상태의 식을 손으로 따라갈 수 있는 작은 수로 쓴다."""

SA = [1.0, 0.9, 0.7, 0.4, 0.1]   # 가상 생존: 나
SB = [1.0, 0.95, 0.85, 0.7, 0.5]  # 가상 생존: 배우자

def year_value(sa, sb, ca, cb, rho):
    both = sa * sb
    only_a = sa * (1 - sb)
    only_b = sb * (1 - sa)
    parts = (both * (ca + cb),
             only_a * max(ca, rho * cb),
             only_b * max(cb, rho * ca))
    return (both, only_a, only_b), parts

CA, CB, RHO = 100, 40, 0.6
print(f"연금: 나 {CA}, 배우자 {CB}, 승계 {RHO:.0%}")
print("해   둘 다  나만  배우자만   그해 기댓값")
total = 0.0
for t in range(1, 5):
    p, v = year_value(SA[t], SB[t], CA, CB, RHO)
    total += sum(v)
    print(f"{t}    {p[0]:.3f} {p[1]:.3f} {p[2]:.3f}      {sum(v):7.2f}")
print(f"할인 없이 합 {total:.2f}")

print("\n승계 비율별: 누가 늦춰야 큰가 (늦추면 금액 1.36배)")
for rho in (0.4, 0.6, 1.0):
    out = []
    for name, ca, cb in (("둘 다 그대로", CA, CB),
                         ("나만 1.36배", CA * 1.36, CB),
                         ("배우자만 1.36배", CA, CB * 1.36)):
        v = sum(sum(year_value(SA[t], SB[t], ca, cb, rho)[1])
                for t in range(1, 5))
        out.append(f"{name} {v:6.1f}")
    print(f"ρ={rho:.0%}: " + " / ".join(out))
