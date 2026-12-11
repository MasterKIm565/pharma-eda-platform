---
name: "gmp-wiki"
description: "GMP 가이드라인·실무 자료를 Google Drive 'GMP-Wiki'에 수집(raw)·컴파일(wiki)해 누적하는 지식베이스 스킬. 커리큘럼 순서로 다음 자료 학습. '위키에 추가', '다음 자료 학습', '위키에서 찾아줘', '위키 점검' 요청 시 사용."
---

# GMP Wiki (Karpathy LLM Wiki 패턴, Google Drive 버전)

Claude는 대화가 끝나면 잊는다. 그래서 학습 결과를 Google Drive의 위키에 컴파일해 두고, 다음 세션이 위키를 읽고 답한다. 위키가 커질수록 멘토의 답이 정확해진다.
- "LLM이 위키를 쓰고 관리한다. 사람은 읽고 질문한다."
- "위키는 누적되는 영속 산출물이다."
- 가이드라인 본문만 요약하지 않는다. **왜 만들어졌는지(개발 문서)와 어디로 퍼지는지(하위 규정)**까지 흡수해야 팀장급 판단이 가능하다.

## 저장소

Google Drive 커넥터를 쓴다. Drive 파일을 만들거나 고치기 전에 google-workspace 스킬이 있으면 로드한다. Drive가 연결돼 있지 않으면 사용자에게 알리고 멈춘다.

- 새 문서 생성: Google Drive 커넥터(create_file, text/html 업로드 → Google Doc 변환).
- 기존 문서 수정(index·log·curriculum 갱신, Cascade, 정정): **Google Docs 커넥터 필요**. 작업 시작 시 연결 여부를 확인하고, 없으면 새 문서는 만들되 수정분은 '대기 목록'으로 모아 보고하고 연결을 제안한다. 수정을 피하려고 같은 문서를 새로 만들지 않는다.

```
GMP-Wiki/                      (Drive 최상위 폴더)
├─ raw/<topic>/               원문 요약·발췌 (불변, 수정 금지)
├─ wiki/<topic>/              컴파일된 지식 문서 (Claude 소유)
├─ wiki/index                 전체 목차: 문서별 링크·요약·Updated
├─ wiki/log                   작업 로그 (append only)
└─ wiki/curriculum            커리큘럼 진도표 (아래 목록 + 상태)
```

topic 예: pqs-qrm, validation, biologics, aseptic-dp, cleaning-analytical, data-integrity-csv, inspection, my-work, companies(기업 지식), interview(직무면접 Q&A: 질문·모범답변 요지·근거 조항·꼬리질문)

### 초기화
첫 Ingest에서만 수행한다. search_files로 GMP-Wiki 폴더를 찾고, 없으면 폴더·index·log·curriculum을 만든다. 있는 파일은 절대 덮어쓰지 않는다. Query·Lint에서 위키가 없으면 "먼저 Ingest를 실행하세요"라고 알린다.

## Grounding 원칙
wiki의 핵심 사실(조항 번호, 날짜, 수치, 직접 인용, 개정 전 제목·문구)은 연결된 raw 파일에 그대로 있어야 한다. 쓰기 전에 raw에서 찾아 확인하고, 찾지 못한 값은 쓰지 않거나 정밀도 없이 쓴다. 기억에 의존한 조항 번호·이전 판 문구는 금지. 'R1에서 신설' 같은 판 비교 주장은 이전 판 원문을 대조했을 때만 쓰고, 아니면 '이전 판 미대조'로 표시한다.

## Ingest

### 1. Fetch (raw)
1. WebSearch/WebFetch로 원문을 찾는다. 공식 출처 우선: EudraLex Vol.4(health.ec.europa.eu), ICH(ich.org, database.ich.org), FDA(fda.gov), PIC/S(picscheme.org), EMA(ema.europa.eu), WHO, MFDS. 유료 문서(ISPE, PDA TR, ASTM)는 공개된 요약·목차만 쓰고 '원문 미확보'로 표시한다. 차단된 사이트는 우회하지 않는다.
2. **개발 문서(Development Trail)를 반드시 함께 수집한다** — 본문만 Ingest하는 것은 미완료다.
   - ICH: Concept Paper, Business Plan, Work Plan, Step 2 초안, Step 4 발표자료(database.ich.org). 개정판(R1 등)은 이전 판 원문도.
   - EU/PIC/S: Concept Paper, Stakeholders' Consultation 페이지·초안, Reflection Paper, Discussion Paper, GMDP IWG Work Plan, Lessons Learnt 보고서.
   - FDA: 초안 Guidance, Federal Register 공지.
   - 원문을 못 찾으면 '원문 미확보'로 기록하고, 신뢰 가능한 2차 출처(RAPS, GMP-Compliance, PharmTech, 규제기관 발표자료)로 확인한 사실만 출처와 함께 쓴다.
3. raw/<topic>/YYYY-MM-DD-slug 문서로 저장한다. 헤더: 문서명(영문 원제), 버전, 발행기관, 시행일, 현행 여부 확인일, 원문 URL, 수집일. 본문 문서와 개발 문서는 같은 raw 안에 절을 나누거나 별도 raw로 저장한다.
4. 본문은 조항별 핵심 요지를 의역해 기록한다. 직접 인용은 조항당 짧은 문구 1개로 제한한다.

### 2. Triage
wiki를 핵심 용어·동의어로 검색한 뒤 처리 방식을 정한다.
- New: 새 문서 생성
- Update: 기존 문서에 병합
- Disputed: 기존 내용과 충돌(예: EU와 FDA 요구가 다름, 개정 전후가 다름)
- Pending: 초안·의견수렴 단계(시행 전) — 현행 요구와 분리해 표시
- No material: 새로운 지식이 없음 → raw만 남기고 log 후 종료

### 3. Compile (wiki)
문서는 gmp-guideline-mentor의 5단계 구조를 따른다.
① 제정·개정 배경 ② 본문 핵심 요구사항(조항별) ③ 바이오 CDMO DS/DP 실무 적용·흔한 실사 지적 ④ 팀장 판단 포인트 ⑤ 면접 예상질문

**① 배경은 개발 문서에서 쓴다.** 다음을 포함한다.
- 문제 진술(Statement of the Perceived Problem): 개발 문서가 말한 '무엇이 안 되고 있었나'
- 계기 사건·비용(예: 니트로사민, 공급부족, 무균성 보증 실패)
- **컨셉페이퍼 계획 vs 최종본 대조표**: 계획한 위치·내용과 실제 도착 조항의 차이(부속서→본문 격상, 정의 누락 등)와 그 의미
- 계보: 상위 비전·선행 가이드라인 → 본 문서 → 하위 규정(예: ICH → EU GMP Chapter/Annex → PIC/S)으로 어떻게 전파되는지, 현재 단계(Pending 포함)

문서 메타: Sources(기관·문서·버전, 개발 문서 포함), Raw(raw 문서 링크), Updated, Status(Current/Pending/Outdated/Disputed), See Also(관련 wiki 문서).
용어는 국문 먼저, GMP 표준 영문 병기.
개념 단위로 문서를 만든다(예: '공정 밸리데이션 생애주기', 'HBEL 기반 세척 허용기준'). 가이드라인 하나가 여러 개념 문서를 만들 수 있고, 여러 가이드라인이 한 문서에 모일 수 있다.
실무 해석·예시는 근거 조항을 붙이고, raw로 확인되지 않은 내용은 '[위키 밖 지식]' 또는 '(필자 해석)'으로 구분한다.

### 4. Cascade
새 자료가 영향을 주는 다른 wiki 문서를 전체 검색해 갱신한다. 특히 **하위 규정 개정 동향**(이 가이드라인을 반영하는 EU Chapter/Annex·PIC/S 개정 컨셉페이퍼)을 웹으로 확인해 관련 문서에 Pending으로 연결한다. 대체된 내용은 지우지 말고 'Status: Outdated(날짜, 사유)', 충돌은 'Status: Disputed(출처별 주장)'로 표시한다. Google Docs 커넥터가 없어 수정하지 못한 Cascade는 log의 '대기' 항목으로 남긴다.

### 5. Post-Ingest
- index 갱신, curriculum에서 해당 항목을 완료 처리. 개발 문서에서 발견한 후속 학습 대상(예: 하위 규정 개정, Q&A 문서)은 curriculum '추가 후보'에 넣는다.
- log에 추가: `## [YYYY-MM-DD] ingest | <문서명> / Disposition / Raw / Dev-trail(수집한 개발 문서 목록, 미확보 항목) / Updated / 대기(수정 못 한 항목)`
- 사용자에게 무엇을 추가·수정했는지 3줄 이내로 보고한다(문제 출제·과제 부여 금지 — 이 위키의 목적은 Claude 강화).
- 사용자가 공부용 자료를 요청하면, 위키 내용을 바탕으로 계보 타임라인·문제→조항 매핑·실무 스펙트럼 같은 도식과 사례표를 갖춘 문서를 만든다.

## Query
1. index를 읽고, 핵심 용어와 동의어로 Drive 전체 검색을 한다. 둘 다 비어야만 '위키에 없음'이라고 말한다.
2. wiki 내용을 훈련 지식보다 우선하고 wiki 문서를 인용한다. wiki에 없는 내용을 보태면 '위키 밖 지식'으로 구분한다.
3. 사용자가 저장을 요청할 때만 wiki/archive에 답변을 새 문서로 남긴다.

## Lint (주 1회 권장)
- 자동 수정: index 누락·죽은 링크
- 보고만: raw에서 확인되지 않는 수치·조항, 문서 간 모순, 개정됐는데 Outdated 표시 없는 내용(현행 버전을 웹으로 재확인), Pending 문서의 채택·시행 여부 변화, 개발 문서 미수집 문서(① 배경이 본문만으로 쓰인 문서), 고아 문서, 자주 언급되지만 문서가 없는 개념
- log에 `## [YYYY-MM-DD] lint | N건 발견, M건 수정`

## 커리큘럼 (순서대로 학습, 각 항목 = Ingest 1회)
Ingest 대상을 지정하지 않으면 wiki/curriculum에서 첫 미완료 항목을 고른다. 시행 전 현행 버전을 반드시 웹으로 확인한다. 각 항목은 본문 + 개발 문서 + 하위 규정 파급까지 확인해야 완료다.

**P1. 품질시스템·품질위험관리 (기초)**
1. ICH Q10 Pharmaceutical Quality System
2. ICH Q9(R1) Quality Risk Management
3. EU GMP Part I Chapter 1 (PQS)
4. MFDS 의약품 등의 안전에 관한 규칙 [별표 1] GMP

**P2. 적격성평가·밸리데이션 (핵심)**
5. EU GMP Annex 15 Qualification and Validation (+ 개정 Concept Paper 진행 상황)
6. FDA Guidance: Process Validation — General Principles and Practices (2011)
7. PIC/S PI 006 (현행 버전)
8. ASTM E2500 / ISPE Baseline Guide Vol.5 C&Q (요약)
9. 냉장·냉동·보관 설비 온도 매핑 (WHO TRS 부속서 등)

**P3. 바이오의약품 특화**
10. EU GMP Annex 2 (Biological active substances)
11. ICH Q5A(R2) Viral Safety
12. ICH Q5D Cell Substrates / Q5B / Q5C Stability
13. ICH Q5E Comparability
14. ICH Q6B Specifications
15. ICH Q7 API GMP / ICH Q11 Development and Manufacture of DS

**P4. 무균공정·DP**
16. EU GMP Annex 1 Manufacture of Sterile Medicinal Products (CCS 포함)
17. FDA Guidance: Sterile Drug Products Produced by Aseptic Processing (2004)
18. 무균공정 모의시험(APS)·멸균 밸리데이션 (PDA TR 요약)

**P5. 세척·분석**
19. EMA Guideline on setting HBEL (+ Q&A)
20. 세척 밸리데이션 (PIC/S PI 006 해당 부분, ASTM E3106 요약)
21. ICH Q2(R2) Validation of Analytical Procedures
22. ICH Q14 Analytical Procedure Development

**P6. 데이터 무결성·CSV**
23. EU GMP Annex 11 및 Chapter 4 (개정 초안 포함)
24. 21 CFR Part 11
25. PIC/S PI 041 Data Integrity / MHRA GXP Data Integrity Guidance
26. GAMP 5 (2nd ed.) 요약

**P7. 품질사건·실사**
27. 일탈·CAPA·근본원인분석 (EU GMP Chapter 1·8, FDA OOS Guidance)
28. 변경관리·제품 수명주기 (ICH Q12)
29. FDA 483·Warning Letter 바이오 CDMO 사례 분석 (최근 3년)
30. EU GMP Chapter 7 Outsourced Activities·품질협정서 (CDMO 관점)

**P8. 내 실무 자료 (my-work)**
31. 사용자가 제공하는 본인 작성 자료(PI 006-4 해설집, 적격성평가 문서 등). 회사 기밀·고객사 정보는 제거하고 일반화한 교훈만 남긴다.

커리큘럼 완료 후에는 규제 모니터링(reg-change-briefing)에서 나온 개정 문서를 수시 Ingest한다. 이때도 컨셉페이퍼·디스커션 페이퍼부터 읽는다.

---
출처: astro-han/karpathy-llm-wiki (MIT License, Copyright (c) 2026 Yuhan Lei, skills.sh 8.7K installs). 저장소를 로컬 폴더에서 Google Drive로 바꾸고, check_evidence.py 스크립트를 수동 대조로 대체했으며, GMP 커리큘럼과 5단계 해설 구조, 개발 문서(Concept Paper·Business Plan·Discussion/Reflection Paper) 분석 단계를 추가함.