"""4장: 화면 L04의 뺄셈을 실제 자료로 다시 한다."""
import json, os, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch04/out/ 의 출력을 읽는다")
    sys.exit(2)
path = Path(root) / "site" / "data" / "lg_life.json"
D = json.loads(path.read_text(encoding="utf-8"))
K = D["kosis"]


def expectancy(q, x):
    S, total = 1.0, 0.0
    for t in range(1, 111 - x):
        a = x + t - 1
        S *= 1 - min(1, q[a] if a < len(q) else 1)
        total += S
    return total + 0.5


def line(label, total, healthy):
    gap = total - healthy
    print(f"  {label}: {total:5.1f} - {healthy:5.1f} = {gap:5.1f}년"
          f" ({gap / total:.0%})")


print("한국, 유병기간 제외 기대여명 2024 (통계청 정의)")
for sex, name in (("m", "남"), ("f", "여")):
    for age in ("0", "65"):
        total = expectancy(D["q"]["ko"][sex], int(age))
        line(f"{name} {age:>2}세", total, K["hle"][sex][age]["2024"])

print("출생 시 남, WHO 건강수명 2023 (WHO 정의)")
for code, name in (("ko", "한국"), ("en", "미국"), ("es", "멕시코")):
    total = expectancy(D["q"][code]["m"], 0)
    line(name, total, K["hale"]["0"][code]["m"])

print("60세 남(한국), WHO 정의")
line("남 60세", expectancy(D["q"]["ko"]["m"], 60), K["hale"]["60"]["ko"]["m"])

total = expectancy(D["q"]["ko"]["m"], 0)
a, b = K["hle"]["m"]["0"]["2024"], K["hale"]["0"]["ko"]["m"]
print(f"\n한국 남 출생 시 건강수명 두 값: {a} 와 {b}, 차 {b - a:.1f}년")

print("\n한국 전체, 출생 시 유병기간 제외 기대여명의 흐름")
series = K["hle"]["t"]["0"]
print("  " + "  ".join(f"{y}:{v}" for y, v in sorted(series.items())[:4]))
print("  " + "  ".join(f"{y}:{v}" for y, v in sorted(series.items())[4:]))
