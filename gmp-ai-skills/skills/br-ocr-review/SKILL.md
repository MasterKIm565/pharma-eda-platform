---
name: br-ocr-review
description: 스캔한 수기 제조기록서·시험성적서에서 값을 OCR로 찾아 출처(페이지·박스·이미지)와 함께 제시하고, GDP·데이터 완전성 점검 후 사람 검토 큐로 넘긴다(tools/br_ocr). 'BR 값 추출', '수기 기록 디지털화', 'OCR 대조', '정정 흔적 확인' 요청 시 사용.
---

# BR OCR Review — AI는 찾고, 사람이 확정한다

## 용도 정의 (Intended use)
- 비중요(non-critical) 보조 용도: 값의 **위치를 찾고 후보를 제안**한다. GMP 기록에 값을 쓰지 않는다.
- 모든 값은 원본 이미지와 함께 제시하고, 사람이 확인해 `review_queue.csv`의 reviewer_value·initials·date를 채운 것만 분석으로 넘어간다.
- 근거: Annex 22 초안의 사람 검토(HITL)·신뢰도 기반 '미결정' 처리, Annex 11/Chapter 4의 추적성(ALCOA+). 2026 EMA 워크숍 보고서는 감독만으로 검증 부족을 메울 수 없다고 보므로, 이 툴의 성능은 `evaluate`로 측정해 남긴다.

## 절차
1. `python -m br_ocr.extract` — 템플릿 박스별로 잘라 OCR(Tesseract, 2개 독립 판독), 박스 이미지 저장
2. 자동 점검: 필수 기재 누락, 숫자 판독 불가, 범위 이탈, 단일선 정정 흔적(GDP: 서명·날짜·사유 확인), 수율 재계산 불일치, 두 판독 불일치, 낮은 신뢰도
3. 하나라도 걸리면 REVIEW. 아무것도 없을 때만 AUTO_OK
4. `output/review_queue.html`에서 이미지를 보고 사람이 확정
5. `python -m br_ocr.evaluate` — 정답 대비 혼동행렬(놓친 건 FN이 0인지가 핵심)
6. `python -m br_ocr.analyze` — 확정 데이터로 gmp_stats 분석(수율 I-MR, Ppk)

## 철칙
- OCR 신뢰도만으로 통과시키지 않는다. v1에서 48.9를 43.9로 읽고도 신뢰도가 높아 통과한 사례가 있었다 → 이중 판독과 교차 계산으로 막았다.
- 정정 흔적은 값 판단이 아니라 GDP 확인 사항으로 올린다.
- 실제 회사 문서는 사내 승인된 AI·저장소에서만 처리한다. 외부 서비스에 올리지 않는다.
