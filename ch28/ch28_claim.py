"""세 나라의 연금 개시 비율을 다시 쓴다(가상 입력 1개 포함)."""


def factor(age, rule):
    if rule["type"] == "ssa":
        fra = rule["fra"]
        if age < fra:
            m = round((fra - age) * 12)
            cut = min(m, 36) * 5 / 900 + max(0, m - 36) * 5 / 1200
            return 1 - cut
        return 1 + min(age - fra, 70 - fra) * 0.08
    d = age - rule["normal"]
    return 1 + d * (rule["early"] if d < 0 else rule["delay"])


RULES = {
    "한국": {"type": "lin", "normal": 65, "early": 0.06,
             "delay": 0.072, "lo": 60},
    "미국": {"type": "ssa", "fra": 67, "lo": 62},
    "멕시코": {"type": "lin", "normal": 65, "early": 0.05,
               "delay": 0.0, "lo": 60},
}

print("개시 나이   한국   미국  멕시코")
for age in range(60, 71):
    cells = [f"{factor(age, r):.2f}" if age >= r["lo"] else "  - "
             for r in RULES.values()]
    print(f"  {age}세    " + "   ".join(cells))

base = 1_000_000                       # 가상: 정상 나이의 월 수령액
print("정상 나이 월 100만(가상)일 때, 가장 이른 나이 대 가장 늦은 나이")
for name, r in RULES.items():
    early, late = factor(r["lo"], r), factor(70, r)
    print(f"  {name}: {base * early / 1e4:.0f}만 / "
          f"{base * late / 1e4:.0f}만 (폭 {late - early:.2f}배)")

real = 100 * 1.03 ** -6                # 가상: 물가가 해마다 3%
print(f"가상 물가 3%: 6년 뒤 100원의 값어치 {real:.1f}원")
