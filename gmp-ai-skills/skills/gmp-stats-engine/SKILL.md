---
name: gmp-stats-engine
description: GMP 공정 데이터 통계(관리도, Cpk/Ppk, TOST, ANOVA, 안정성 pooling)를 고정된 Python 코드(tools/gmp_stats)로 계산하고 해석. 'Cpk 계산', '관리도 그려줘', '동등성 검정', '안정성 데이터 pooling', 'PPQ 통계' 요청 시 사용.
---

# GMP Stats Engine — 모델은 고르고 설명하고, 숫자는 코드가 낸다

## 왜 이렇게 나눴나
- EU GMP Annex 22 **초안**(2025, 시행 전): 생성형 AI·LLM은 같은 입력에도 결과가 달라질 수 있어 중요 GMP 용도에 쓰지 않는다. 2026년 EMA 워크숍 보고서는 기술명 대신 용도·위험으로 판단하는 방향을 시사했지만 최종본은 아니다.
- 그래서 **LLM은 계산하지 않는다.** 방법을 고르고, 스크립트를 실행하고, 출력 JSON을 그대로 인용해 해석만 한다.
- 실행되는 것은 사람이 검토한 고정 코드다(ML 아님 → Annex 22가 아니라 Annex 11/GAMP 5 대상).
- PIC/S PI 006-4(2026-10-01 시행)는 PQ 통계 도구(4.3.3.5), 통계 설계의 과학적 건전성(5.2.10), 배치 내·간 변동성과 사전 정당화된 Cpk 기준(5.2.11), OPV의 Cpk/Ppk(5.6.5)를 다룬다. 이 엔진은 그 계산을 재현 가능하게 만든다.

## 철칙
1. 답에 쓰는 모든 숫자는 `python -m gmp_stats ...` 출력에서 그대로 복사한다. 암산·추정 금지.
2. 출력 JSON(입력 파일 SHA-256, 버전, 실행 시각 포함)을 `--out`으로 저장하고 경로를 알려준다.
3. 경고(warnings)는 빠짐없이 전달한다: 불안정 공정의 Cpk, n<30, 정규성 기각.
4. 판정과 처분은 QA 권한이다. 결과는 "판단 근거"로만 쓴다.
5. 이 툴은 **밸리데이션되지 않은 상태로 배포**된다. GMP 판정에 쓰려면 사용 목적을 정의하고 GAMP 5 Category 5 수준의 CSV(요구사항, 위험평가, `tests/`를 출발점으로 한 시험, 변경·형상 관리)를 거친다. 그 전에는 경향 파악·조사 보조 같은 비중요 용도로만 쓰고, 판정용 수치는 검증된 툴(JMP 등)과 대조한다.

## 방법 고르기
| 질문 | 명령 |
|---|---|
| 배치별 1개 값이 안정한가 | `spc data.csv --col X` (I-MR, WE1-4 + Nelson 추세) |
| 규격을 만족할 능력이 있나 | `capability data.csv --col X --lsl L --usl U` (Cp/Cpk within, Pp/Ppk overall, Ppk 95% CI) |
| 변경 전후·두 사이트가 동등한가 | `tost ref.csv test.csv --col X --low -d --high d` (Welch TOST, 90% CI) |
| 여러 그룹 평균이 다른가 | `anova data.csv --col X --group G` (+ Levene) |
| 안정성 배치를 합쳐도 되나 | `stability data.csv --time T --value Y --batch B` (ANCOVA, 0.25 유의수준: ICH Q1E 방식. ICH Q1(2026 Step 4) 13.2와의 일치는 원문으로 확인) |

`--out record.json`은 하위 명령 앞에 둔다.

## 출력 형식
- 표: 변수 | 방법 | 결과(JSON 그대로) | 경고 | 해석 | 권고
- 데이터 출처·기간·제외 데이터와 사유
- 맺음말: "통계 결과는 판단 근거이며 판정·처분은 품질부서가 한다."
