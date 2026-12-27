# 100세 비용 — 파이썬 코드판(퇴직연금 9권)의 코드

지은이 Jason Lee. 책에 실린 실험 스크립트와 실행 결과를 장별로 모은 저장소입니다.

## 구성

| 폴더 | 장 | 스크립트 |
|---|---|---|
| `ch01/` | 1장 생존확률로 계획 나이 정하기 | ch01_check.py, ch01_survival.py |
| `ch02/` | 2장 부부는 둘 중 한 명이 오래 산다 | ch02_check.py, ch02_couple.py |
| `ch03/` | 3장 수명은 숫자 하나가 아니다 | ch03_check.py, ch03_improve.py |
| `ch04/` | 4장 건강한 기간과 아픈 기간 | ch04_check.py, ch04_sullivan.py |
| `ch05/` | 5장 치매와 인지 저하 | ch05_check.py, ch05_logistic.py |
| `ch06/` | 6장 나이 들수록 의료비는 | ch06_check.py, ch06_interp.py |
| `ch07/` | 7장 공적보험이 막아 주는 것과 아닌 것 | ch07_cap.py, ch07_premium_pv.py |
| `ch08/` | 8장 큰 병 한 번 | ch08_common_random.py, ch08_shock.py |
| `ch09/` | 9장 물가와 준비 금액 | ch09_quantile.py, ch09_reserve.py, ch09_ruin.py |
| `ch10/` | 10장 간병이 시작되는 나이 | ch10_prev.py, ch10_start.py |
| `ch11/` | 11장 간병은 얼마나 오래 | ch11_fan.py, ch11_geom.py |
| `ch12/` | 12장 재가에서 시설로 | ch12_path.py, ch12_screen.py |
| `ch13/` | 13장 간병비 부채꼴 | ch13_fan.py, ch13_site.py |
| `ch14/` | 14장 가족 돌봄과 준비 방법 | ch14_care.py, ch14_site.py |
| `ch15/` | 15장 한 줄 답 | ch15_det.py, ch15_site.py |
| `ch16/` | 16장 분포로 읽기 | ch16_mc.py, ch16_site.py |
| `ch17/` | 17장 무엇이 소진을 만드나 | ch17_off.py, ch17_site.py |
| `ch18/` | 18장 지속 가능한 지출 | ch18_bisect.py, ch18_site.py |
| `ch19/` | 19장 한 사람이 먼저 떠난 뒤 | ch19_couple.py, ch19_site.py |
| `ch20/` | 20장 지출 조절과 건강검진 | ch20_rule.py, ch20_site.py |
| `ch21/` | 21장 연금은 언제 받나 | ch21_claim.py, ch21_pv.py |
| `ch22/` | 22장 부부의 개시 전략 | ch22_grid.py, ch22_toy.py |
| `ch23/` | 23장 종신연금과 스스로 꺼내기 | ch23_fair.py, ch23_site.py |
| `ch24/` | 24장 연금 가격 점검 | ch24_quote.py, ch24_site.py |
| `ch25/` | 25장 어디서 살고 집을 어떻게 쓸까 | ch25_care_pv.py, ch25_site_check.py |
| `ch26/` | 26장 먼저 정할 세 가지 | ch26_rank_toy.py, ch26_site_rank.py |
| `ch27/` | 27장 수명과 의료 | ch27_life_toy.py, ch27_site_life.py |
| `ch28/` | 28장 간병과 연금 | ch28_claim.py, ch28_site_oop.py |
| `ch29/` | 29장 국가 판 가정값 | ch29_count.py, ch29_site_cc.py |
| `ch30/` | 30장 근거 장부와 검증 | ch30_hand.py, ch30_site_tests.py |

각 장 폴더의 `out/` 에 저자의 환경에서 실제로 돌려 얻은 출력이 있습니다.

## 실행

환경: Python 3.10 이상(표준 라이브러리만 사용). 일부 스크립트는 Node.js(저자 환경 v24)도 씁니다(`node` 가 PATH 에 있어야 함).

```
python -B ch01/ch01_check.py
```

- 가상 자료를 쓰는 스크립트는 다른 자료 없이 돕니다.
- 사이트 자료를 읽는 스크립트는 환경변수 `AIPORT_ROOT`(사이트 소스 루트: `site/`, `test/`, `src/` 를 가진 폴더)를 지정해야 돕니다. 이 저장소에는 사이트 소스와 수집 자료가 들어 있지 않습니다. 변수가 없으면 안내 한 줄을 찍고 종료 코드 2 로 끝납니다. 이때는 각 `out/` 의 출력을 읽으십시오.
- 스크립트는 읽는 폴더에 쓰지 않습니다. `python -B` 로 돌리십시오.
- 연구·교육용 계산이며 투자·보험·연금 권유가 아닙니다.

## 라이선스

MIT (LICENSE)
