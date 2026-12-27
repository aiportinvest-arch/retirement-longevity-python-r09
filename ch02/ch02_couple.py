"""2장: 부부의 세 확률(가상 생명표)과, 독립 가정을 푸는 간단한 섞기."""


def toy_life(x, q65, n):
    """가상의 생존 벡터. 65세 사망확률 q65, 한 살마다 9.5% 증가."""
    S = [1.0]
    for t in range(1, n + 1):
        S.append(S[-1] * (1 - min(1.0, q65 * 1.095 ** (x + t - 66))))
    return S


def couple(Sa, Sb, rho=0.0):
    """rho=0 은 독립, rho=1 은 같은 운(한쪽 순위가 다른 쪽과 같음)."""
    both = [(1 - rho) * a * b + rho * min(a, b) for a, b in zip(Sa, Sb)]
    either = [a + b - c for a, b, c in zip(Sa, Sb, both)]
    one = [e - c for e, c in zip(either, both)]
    return both, either, one


def years(v):
    return sum(v[1:])


n = 110 - 62
Sa = toy_life(65, 0.012, n)   # 가상의 '나' 65세
Sb = toy_life(62, 0.008, n)   # 가상의 배우자 62세
B, E, O = couple(Sa, Sb)
print("가상 부부(65세, 62세), 평균 해 수")
print(f"  둘 다 {years(B):5.1f}  한 명 이상 {years(E):5.1f}"
      f"  한 명만 {years(O):5.1f}")
print(f"  내 해 {years(Sa):.1f} + 배우자 해 {years(Sb):.1f}"
      f" = 둘 다 + 한 명 이상 {years(B) + years(E):.1f}")

t = 20
print(f"\n{t}년 뒤(나 85세): Sa={Sa[t]:.3f} Sb={Sb[t]:.3f}")
print(f"  둘 다 {B[t]:.3f}  한 명 이상 {E[t]:.3f}  한 명만 {O[t]:.3f}")

print("\n두 생존이 함께 움직이는 정도(rho)를 바꾸면")
for rho in (0.0, 0.2, 0.5, 1.0):
    B, E, O = couple(Sa, Sb, rho)
    print(f"  rho {rho:.1f}: 둘 다 {years(B):5.1f}  한 명 이상"
          f" {years(E):5.1f}  한 명만 {years(O):5.1f}")
