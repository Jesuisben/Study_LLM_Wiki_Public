# Source priority

하나의 source priority를 모든 판단에 사용하지 않는다. **질문 선택 / 학습 범위**, **사용자가 실제로 무엇을 했는지**, **기술적으로 무엇이 맞는지**, **학습 범위 확인**, **회사별 우선순위**는 서로 다른 판단이다.

## A. 질문 선택 / 학습 범위 우선순위

목표는 "무엇을 준비해야 하는가?"를 정하는 것이다.

1. **학원 면접자료** — 가장 높은 실전 question/prompt baseline. 질문·prompt·유의사항·자기소개 지침을 우선 Coverage한다.
2. 실제 제출 이력서·자기소개서·지원서에서 방어해야 하는 내용
3. 실제 프로젝트·포트폴리오·GitHub에서 방어해야 하는 내용
4. 신입·주니어 웹 개발자 Universal Core
5. 회사별 공고·사업·기술스택·직무에 따른 Company Overlay
6. 일반적인 Additional Generic Questions / 추가 예상질문

Coverage는 합집합으로 확보한다.

`Generic Canonical Coverage = Academy Required Pool ∪ Resume / Project Defense ∪ Universal Web Developer Core ∪ Additional Generic Questions`

`Company Coverage = Generic Canonical Coverage ∪ Company Overlay`

기존 4-layer 표현 `Universal Core ∪ Resume / Project Defense ∪ Academy Baseline ∪ Company Overlay`도 같은 non-replacement 의도를 보존하는 호환 표현이다. 학원자료가 최상위 question baseline이라는 뜻은 **학원 기술답변이 기술적 사실의 최종 권위라는 뜻이 아니다.** 회사별 모드에서도 낮은 우선순위라고 Academy 질문 pool이나 공통 인성질문을 자동 삭제하지 않는다.

## B. 사용자가 실제로 무엇을 했는지

목표는 "이 기술/역할을 사용자가 실제로 어느 수준까지 했는가?"를 판단하는 것이다.

1. 사용자의 최신 직접 진술
2. 사용자 개인 브랜치·commit·PR 등 개인 기여를 식별할 수 있는 GitHub 기록
3. 실제 제출 이력서·자기소개서·지원서와 포트폴리오의 역할/담당 표기
4. 현재 프로젝트 코드·설정 — 프로젝트에 무엇이 존재하는지 증명하지만 작성자 증거가 없으면 개인 구현으로 자동 승격하지 않음
5. 교육/학습자료 — 학습·실습 범위 확인용

`저장소에 있다`와 `사용자가 직접 구현했다`는 같은 사실이 아니다. 자료끼리 충돌하면 조용히 덮어쓰지 말고 `references/evidence-audit.md` 규칙에 따라 범위를 좁히거나 충돌을 분리한다.

## C. 기술 개념의 정확성 / 사실 검증

목표는 "이 답변이 기술적으로 맞는가?"를 검증하는 것이다.

1. 공식 기술 문서·표준·현재 버전의 공식 개념
2. 최신의 신뢰 가능한 기술 자료
3. 실제 프로젝트 코드 — "어떻게 사용했는가"의 사례 근거
4. 일반 기술면접 지식
5. 학원 면접자료의 답변/스크립트

학원 면접자료는 기술 개념의 **최종 권위가 아니다**. 오래되거나 부정확한 답변이 있으면 질문/prompt는 원문 그대로 유지하되 추천 답변은 검증된 내용으로 교정한다.


## Technical Truth / Freshness Gate

Technical Truth and Freshness are verified independently from Academy wording. Use this authority order:

1. **official documentation** / standards / current official concepts;
2. current high-quality technical evidence when official material is insufficient;
3. actual project code for project-specific behavior;
4. verified general technical knowledge;
5. Academy answer/script material.

Refresh or re-verify claims when they are **version-sensitive**, involve framework/API behavior, legacy practices, commonly misexplained interview facts, or any claim the agent is materially uncertain about. An outdated Academy answer never outranks current technical truth.

## D. 학습 범위 확인

LLM Wiki, 수업자료, 실습 노트는 사용자가 무엇을 배웠는지 확인하는 근거다. "배웠으니 당연히 안다"고 설명을 생략하는 근거가 아니다. 학습 흔적은 `Zero-Prerequisite` 설명의 시작점을 조절할 뿐, Bean·HTTP Header·JWT·DI 같은 개념을 이미 안다고 가정하게 만들지 않는다.

## E. 회사별 S+ / S / A / B 우선순위

회사별 Priority Map은 **현재 회사·직무 직접 근거**를 가장 강하게 반영한다.

1. 현재 공식 채용공고·구인카드·채용 페이지의 필수/우대요건과 **실제 업무**
2. 회사 공식 홈페이지·사업/서비스·기술 관련 공식 자료
3. 해당 회사에 실제 제출한 지원서·이력서·자기소개서
4. 사용자의 프로젝트/기술 중 해당 직무와 직접 연결되는 근거
5. 학원 질문 pool과 Universal Core의 일반적 중요도

- `S+`: company-critical, 가장 깊게 공부
- `S`: 높은 우선순위
- `A`: 가치 있는 대비
- `B`: 낮은 우선순위지만 자동 삭제 아님

S+/S/A/B는 Coverage 삭제 권한이 아니라 **학습 순서와 깊이**를 조절하는 도구다. 예를 들어 Java/JSP/Oracle/Spring 공고라면 해당 영역을 S+/S로 올릴 수 있지만 Academy Original Interview Pool의 다른 질문을 없애지 않는다.

## F. 회사 사실 / 전형 형식

1. 회사 공식 채용공고·채용 페이지·공식 홈페이지
2. 신뢰 가능한 보조 자료
3. 일반 대비/추정

공개되지 않은 전형 형식은 회사 사실로 단정하지 않고 `[일반 대비/추정]`으로 표시한다.

## G. 학원 원문이 무엇이었는가

학원에서 실제로 어떤 질문·prompt·조언·표현을 제공했는지를 확인할 때는 해당 **학원 원문 자료 자체가 최우선 근거**다. 이 우선순위는 원문 확인에만 적용되며 기술적 사실 검증과 혼동하지 않는다.

## 공통 최신성 규칙

업로드 날짜/timestamp만으로 최신성을 단정하지 않는다. 문서 본문의 시점과 실제 상태를 확인한다. 현재 공고·희망연봉 시장정보·교육/수상/프로젝트의 예정/완료 상태처럼 변하는 사실은 제작 시점의 현재 근거로 다시 검증한다.

## H. Personal Answer Authority

개인 인성·성향·선호·면접 답변 문구는 기술 사실과 별도 권위 순서를 사용한다.

```text
latest direct user decision
> Approved Answer Lock / Rejected Phrase Lock
> verified current personal facts
> submitted application/resume wording
> Academy answer examples
> older generated drafts
```

낮은 권위 source가 높은 권위의 최신 사용자 지시를 되돌릴 수 없다. 과거 문서나 Academy 예시가 이미 LOCKED된 답변을 조용히 reopen하거나 stale wording으로 되돌리면 FAIL이다.

Pre-production workshop에서 `User Answer Preference Ledger`를 만들고 topic별로 `confirmed facts / confirmed stance / approved wording / rejected wording / undecided choices / source / freshness`를 기록한다.

- 승인한 답변은 **Approved Answer Lock**으로 보존한다.
- 거부한 표현은 **Rejected Phrase Lock**으로 보존한다.
- Approved Answer Lock을 이유 없이 의역하거나 Rejected Phrase Lock을 과거 자료에서 다시 살리면 FAIL이다.
- 특정 사용자 이력서 문장을 Skill source의 **영구 canonical wording**으로 하드코딩하지 않는다. runtime마다 최신 직접 지시와 최신 authoritative resume/self-introduction source에서 다시 추출한다.
