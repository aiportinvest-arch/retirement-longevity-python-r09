"""21장 (a): 개시 나이 비율·손익분기·현재가치를 가상 입력으로 다시 쓴다."""

def claim_factor(a, rule):
    if rule["type"] == "ssa":
        fra = rule.get("fra", 67)
        if a < fra:
            m = round((fra - a) * 12)
            cut = (m * 5 / 900 if m <= 36
                   else 36 * 5 / 900 + (m - 36) * 5 / 1200)
            return 1 - cut
        return 1 + min(a - fra, 70 - fra) * 0.08
    d = a - rule["normal"]
    return 1 + d * (rule["early"] if d < 0 else rule["delay"])

def breakeven(f1, a1, f2, a2):
    return None if f1 == f2 else (f2 * a2 - f1 * a1) / (f2 - f1)

def breakeven_rate(f1, a1, f2, a2, r, x=60):
    """할인율 r 을 넣으면 손익분기는 몇 살인가(해마다 더해 찾는다)."""
    early = late = 0.0
    for age in range(x + 1, 131):
        d = (1 + r) ** (age - x)
        early += f1 / d if age > a1 else 0
        late += f2 / d if age > a2 else 0
        if age > a2 and late >= early:
            return age
    return None

KO = {"type": "lin", "normal": 65, "early": 0.06, "delay": 0.072}
US = {"type": "ssa", "fra": 67}
MX = {"type": "lin", "normal": 65, "early": 0.05, "delay": 0}
print("개시 나이   한국식  미국식  멕시코식")
for a in (60, 62, 65, 67, 70):
    us = f"{claim_factor(a, US):.3f}" if a >= 62 else "  -  "
    print(f"   {a}세      {claim_factor(a, KO):.3f}   {us}"
          f"    {claim_factor(a, MX):.3f}")
f60, f70 = claim_factor(60, KO), claim_factor(70, KO)
print(f"한국식 손익분기  60/65: {breakeven(f60, 60, 1, 65):.2f}세"
      f"   65/70: {breakeven(1, 65, f70, 70):.2f}세")
print(f"미국식 손익분기  62/67: {breakeven(0.7, 62, 1, 67):.2f}세"
      f"   67/70: {breakeven(1, 67, 1.24, 70):.2f}세")
print("할인율을 넣은 손익분기(한국식, 연 단위)")
for r in (0.0, 0.01, 0.02, 0.03):
    a = breakeven_rate(f60, 60, 1, 65, r)
    b = breakeven_rate(1, 65, f70, 70, r)
    print(f"  할인율 {r:.0%}: 60/65 {a}세, 65/70 {b}세")
