"""상태 기호 세기와 반올림 표시를 다시 쓴다(가상 표)."""
import math

ROWS = [("나이", "●"), ("자산", "○"), ("지출", "○"), ("연금", "◐"),
        ("수익", "◐"), ("의료비", "●/◐/○"), ("간병", "◐/○"),
        ("생명표", "●")]                       # 가상으로 다시 적은 상태

only = sum(s == "●" for _, s in ROWS)
has = {m: sum(m in s for _, s in ROWS) for m in "●◐○"}
print(f"줄 {len(ROWS)}개, ●로만 된 줄 {only}개")
print(f"◐ 포함 {has['◐']}개, ○ 포함 {has['○']}개")
print(f"'●만 + ◐ 포함 + ○ 포함' = {only + has['◐'] + has['○']}")

worst = {}
for name, s in ROWS:                          # 가장 낮은 상태 하나로
    worst[name] = "○" if "○" in s else "◐" if "◐" in s else "●"
print("한 줄에 하나만:", {m: list(worst.values()).count(m)
                          for m in "●◐○"})

print("1,411/2,000 과 65/2,000 을 한 자리 백분율로")
for k in (1411, 65):
    p = k / 2000 * 100
    half_up = math.floor(k * 10 / 20 + 0.5) / 10     # 정수에서 반올림
    print(f"  {p!r}: 서식 %.1f -> {p:.1f}, 반올림 올림 -> {half_up:.1f}")
