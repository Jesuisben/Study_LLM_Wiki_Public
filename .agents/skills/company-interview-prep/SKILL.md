---
name: company-interview-prep
description: "범용 또는 회사별 신입·주니어 웹 개발자 면접 준비에서 채용공고, 이력서, 지원서, 포트폴리오, GitHub 프로젝트, 학원 면접자료를 근거로 교재·예상질문·프로젝트 방어를 준비해야 할 때 사용한다. 사용자가 실제로 본 파일명·클래스명·설정 파일을 정식 개념과 연결해 초심자 수준으로 설명해야 하는 경우도 포함한다."
metadata:
  author: "Repository owner"
  version: "1.2.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "interview, job-application, company-research, portfolio, evidence, academy, answer-quality"
---

# Company Interview Prep

## 목적

범용 신입·주니어 웹 개발자 면접 준비와 회사별 맞춤 준비 모두에서 **면접에서 실제로 말할 수 있는 수준까지 이해시키는 교과서**를 만든다. 단순 예상질문 생성기가 아니다. 사용자가 프로젝트에서 `AppRoutes.tsx`, `SecurityConfig.java`, `MemberService`, `Dockerfile`, `.github/workflows/*.yml`, `main.tf`처럼 익숙하게 본 이름을 출발점으로 개발자 공용 언어와 정식 기술 개념으로 번역한다.

학원에서 제공한 면접자료는 **무엇을 공부할지 정하는 질문 Coverage의 최우선 실전 baseline**으로 활용한다. 다만 학원 기술답변은 기술적 사실의 최종 권위가 아니며, 기존 Universal Core·이력서/프로젝트 방어·회사별 추가 대비를 대체하지 않는다.

## 가장 중요한 규칙

1. **학원 원문 질문·prompt는 불변이다.** 질문 문장이나 주제형 prompt를 더 자연스럽게 의역·현대화·합성하지 않는다. 다만 `same intent + required answer components + required depth`가 모두 동등한 semantic duplicate는 실제 raw source wording 중 하나를 대표 원문으로 1회 표시할 수 있다. 합쳐진 모든 raw source와 attached guidance는 내부 traceability에 보존하고 새 합성 질문은 만들지 않는다.
2. **파일명·클래스명을 곧바로 정식 기술 용어로 승격하지 않는다.** 먼저 프로젝트 고유 이름, 관례적 이름, 공식 프레임워크 API, 아키텍처 역할, 표준/CS 개념 중 무엇인지 판별한다.
3. `AppRoutes.tsx`는 React Router의 공식 파일명이 아니다. 프로젝트에서 붙인 파일명일 수 있으며, 코드에 따라 Route Configuration / Route Definitions 역할을 할 수 있다. `Routing Table`을 React Router가 정한 공식 명칭처럼 가르치지 않는다.
4. `SecurityConfig.java` 역시 Spring Security의 공식 파일명이 아니다. 설정 클래스라는 프로젝트/관례적 이름과 `@Configuration`, Bean, `SecurityFilterChain`, Security Filter Chain, Authentication, Authorization, SecurityContext 같은 실제 개념을 구분한다.
5. **설명되지 않은 전문용어로 다른 전문용어를 설명하지 않는다.** 새로 등장한 핵심 전문용어는 그 자리에서 full English name, 한글 뜻, 쉬운 설명, 왜 필요한지, 필요한 선행개념을 풀어준다.
6. 면접 표현을 만들어 놓고 끝내지 않는다. 그 문장에 들어간 `Client-side Routing`, `Route Configuration`, `HandlerAdapter`, `Proxy`, `Persistence Context` 같은 단어 자체를 사용자가 모를 수 있다는 전제로 다시 풀어준다.
7. 프로젝트에서 사용했다고 말하려면 근거가 필요하다. 프레임워크 내부에 존재한다는 사실과 사용자가 직접 작성·설정했다는 사실을 분리한다.
8. 개인적인 성격, 단점, 감정, 갈등, 어려움, 선택 이유, 행동, 의견을 자료에 없는데 그럴듯하게 창작하지 않는다.
9. 회사별로 S+ / S / A / B 우선순위를 다시 산정한다. 모든 회사에 같은 기술 순서를 복사하지 않는다. 이 등급은 **학습 우선순위와 깊이**를 정할 뿐 공통 Coverage를 삭제하는 권한이 아니다.
10. **Coverage는 합집합으로 유지한다.** `Generic Canonical Coverage = Academy Required Pool ∪ Resume / Project Defense ∪ Universal Web Developer Core ∪ Additional Generic Questions`로 범용 전체를 만들고, 회사별 모드는 `Company Coverage = Generic Canonical Coverage ∪ Company Overlay`로 확장한다.
11. **질문 선택과 사실 검증을 분리한다.** 학원 면접자료는 실전 질문 pool에서 최우선 baseline이지만 기술적 사실의 최종 권위는 아니다. 질문은 원문 그대로 살리고 추천 답변은 최신 공식 개념과 실제 근거로 검증한다.
12. 본질문에는 본질문이 묻는 것을 먼저 답한다. `DI란 무엇인가요?`라면 먼저 DI의 정의와 핵심 의미를 답하고, `프로젝트에서는 DI를 어떻게 사용했나요?` 같은 프로젝트 적용은 자연스러운 꼬리질문으로 확장한다.
13. `면접에서 이렇게 답하기`는 실제 입으로 말할 수 있는 자연스러운 한국어로 쓴다. 보고서·컨설팅·AI 문체를 답변에 넣지 않는다.

## 증거 라벨

교과서의 사실은 가능한 한 다음 Evidence Label로 구분한다.

- `[회사 확인]`: 공고, 공식 채용/회사 자료로 확인
- `[지원서 확인]`: 실제 제출한 이력서·자기소개서·지원서로 확인
- `[프로젝트 확인]`: GitHub 코드, README, 포트폴리오 등 실제 프로젝트 근거로 확인
- `[교육/학습 확인]`: 수업자료·학습노트에서 확인한 학습 범위
- `[일반 기술면접 지식]`: 프레임워크/표준/CS의 일반적인 설명
- `[일반 대비/추정]`: 회사가 공개하지 않은 전형 형식 등에 대한 대비용 추정

Academy Label은 별도로 쓴다.

- `[학원 원문 질문]`: 학원자료에 실제 질문 문장으로 존재
- `[학원 원문 항목]`: 질문형 문장은 아니지만 학원자료가 준비 대상으로 제시한 prompt/주제
- `[학원 빈출]`: 학원자료가 실제 빈출이라고 명시하거나 별도의 충분한 근거가 있을 때만 사용

Evidence Label과 Academy Label은 서로 대체하지 않는다. 자세한 출처 우선순위는 `references/source-priority.md`, 경험 과장 방지는 `references/evidence-audit.md`를 따른다.

## 실행 상태 계약

실행은 다음 의미 순서로 진행한다.

`MODE RESOLUTION -> PRECHECK / SOURCE INVENTORY -> QUESTION INVENTORY -> SEMANTIC NORMALIZATION / DEDUPLICATION -> QUESTION ROUTING -> PERSONALIZED ANSWER WORKSHOP -> FINAL PRE-RUN READY CHECK -> MARKDOWN PRODUCTION APPROVAL -> MARKDOWN PRODUCTION -> MARKDOWN VERIFICATION -> USER MARKDOWN REVIEW -> PDF GENERATION -> PDF RENDER / PARITY QA -> USER PDF REVIEW -> DOCX GENERATION -> DOCX QA -> FINAL CROSS-ARTIFACT VERIFICATION -> RELEASE`

### MODE RESOLUTION

- 회사 정보가 없으면 **범용 모드**다.
- 회사/채용공고/구인카드/특정 지원 회사 정보가 있으면 **회사별 모드**다.
- 회사별 모드는 범용 공통핵심을 버리지 않고 Company Overlay와 S+/S/A/B를 추가한다.

### PRECHECK / SOURCE INVENTORY

채용공고, 회사 공식 페이지, 실제 제출 지원서, 이력서/자기소개서, 포트폴리오, GitHub, 학습자료, 학원 면접자료, 기존 면접교재를 먼저 전수 탐색한다. 사용자가 이미 준 자료로 해결할 수 있는 사실을 다시 묻지 않는다. 문서가 여러 버전이면 업로드 timestamp만 보지 않고 본문 시점과 실제 역할을 확인한다.

### QUESTION INVENTORY / SEMANTIC NORMALIZATION / QUESTION ROUTING

모든 source에서 질문과 방어 주제를 모은 뒤 의미·required answer component·depth를 기준으로 안전하게 정규화한다. 질문이 사용자의 실제 경험·선호·입장·수치·자기평가에 의존하면 `PERSONALIZED_COLLABORATIVE`, 객관 기술지식으로 답할 수 있으면 `AUTONOMOUS_TECHNICAL` lane으로 보낸다. 자세한 routing/dedup 규칙은 `references/interview-question-design.md`를 따른다.

### PERSONALIZED ANSWER WORKSHOP

- **모든 개인화 질문**은 `references/personalized-answer-workshop.md`를 거친다.
- 개인화 workshop은 질문을 하나씩 캐묻는 **1문1답(one-question-at-a-time)** 방식이 아니라 batch narrowing loop가 기본이다.
- 접근 가능한 사용자 자료를 먼저 읽고 가능한 답변/대안을 한 라운드에 최대한 일괄 제안한다.
- 자료에서 개인 사실을 확인했더라도 답변은 자동 확정되지 않는다.
- 사용자의 자연어 피드백을 fixed command 없이 해석한다.
- **확정된 답변(locked answers)** 은 이후 review round에서 제거하고 미확정 답변만 다시 제안한다.
- 사실을 모르면 창작하지 않고 가능한 안전한 방향을 먼저 제안한 뒤 사용자만 결정할 수 있는 부분만 남긴다.

### FINAL PRE-RUN READY CHECK

기존 PREFLIGHT의 사실 확인 기능은 이 단계에서 근거 충분성을 검증하는 보조 역할로 남긴다. **Personal Dependency Matrix**의 fact status와 answer collaboration status를 분리한다. REQUIRED 개인화 답변은 `LOCKED` 또는 legitimate `DEFERRED`여야 한다. 회사 정보가 없어 답할 수 없는 항목은 `DEFERRED_COMPANY`로 둘 수 있다. 또한 `references/coverage-verification.md`의 **Full Coverage Ledger**와 `references/evidence-audit.md`의 **Claim Defense Matrix**를 감사해 중요 source claim/topic의 silent omission이 없는지 확인한다. 이 ledger와 내부 매핑은 사용자 교재에 출력하지 않는다.

### MARKDOWN PRODUCTION APPROVAL

workshop과 ready check가 끝난 뒤 사용자에게 **“필요한 준비가 끝났습니다. Canonical Markdown 제작을 시작할까요?”**라고 명시적으로 묻는다. `응`, `좋아`, `그래`, `해줘`, `진행해`, `시작해`처럼 순수 승인만 오면 production으로 들어간다. 새 조건·수정이 섞인 mixed-content approval은 새 조건을 반영한 뒤 다시 ready check와 approval을 거친다. 이 단계가 기존 **PURE APPROVAL GATE**의 역할을 계승한다.

### MARKDOWN PRODUCTION

**MARKDOWN PRODUCTION 이후에는 optional personal 질문을 다시 시작하지 않는다.** 중간 승인이나 `계속할까요?`를 요구하지 않는다. 예상하지 못한 빈칸은 접근 가능한 자료 재탐색 -> 주장 범위 축소 -> 안전한 생략/준비 메모 순으로 처리하고, 치명적인 근거 충돌만 production blocker로 취급한다. 개인 경험을 지어내서 gap을 메우는 것은 금지한다.

### MARKDOWN VERIFICATION / FINAL CROSS-ARTIFACT VERIFICATION

최종본을 한 번 보고 끝내지 않는다. 다음을 확인하고 수정이 생기면 영향받는 downstream 검증을 다시 수행한다. answer-quality semantic 항목은 final raw ready-to-say wording을 **independent semantic review**가 직접 읽어 판정한 뒤 complete observation을 남기고, deterministic behavior oracle은 그 observation의 schema·coverage·failure semantics를 검증한다.

- full source coverage / material omission
- technical freshness / technical correctness
- evidence grounding / unsupported personal fact
- main-answer directness / compound components
- candidate voice / spoken Korean / coach-answer separation
- follow-up answerability / prerequisite closure
- self-contained study / terminology explanation
- pronunciation coverage
- **Spoken Interview Coherence Gate**: 답변 단위의 인접 문장 관계 전체를 독립 의미 검토해 자연스러운 연결, 지시어 대상의 실제 모호성, 질문 형태 적합성, 현재 실무 관행 연결을 확인한다. 특정 접속어·고정 구문을 정답으로 강제하지 않는다.
- **Causal Attribution Gate**: `A 때문에 B했다` 같은 직접 인과는 source/user-confirmed 근거가 있을 때만 허용하고, 근거 없는 학습→프로젝트·전공→개발·수상→행동 인과를 만들지 않는다.
- **Narrative Role Allocation**: Fact Consistency와 Primary Story를 구분한다. 같은 사실의 짧은 재사용은 허용하지만 동일 full narrative를 자기소개·강점·지원동기 등 여러 답변의 primary story로 반복하지 않는다.
- user-facing cleanliness / no internal bookkeeping
- rejected phrase / unintended italic
- PDF/DOCX parity / typography / rendering / stale derivative detection

반복 검증은 finite state convergence로 다룬다. 수정이 없고 required semantic observation과 deterministic gate가 모두 PASS일 때만 완료한다.

## 외부 답변 협업 질문

다음 종류는 사용자의 말투와 판단이 중요하므로 Workshop에서 사용자와 확정한다.

- 자기소개
- 지원동기
- 왜 개발자인가
- 왜 이 회사인가
- 성격 장단점
- 협업/갈등
- 어려웠던 경험
- 강점/약점
- 희망연봉
- 야근/출장/근무조건
- 입사 가능일
- 장기근무 의향
- 마지막 할 말

반면 DI 정의, React Router 원리, JPA 영속성 컨텍스트 같은 객관 기술 설명은 필요한 근거를 수집한 뒤 자율적으로 작성한다.

## 산출물

최종 산출물은 Markdown/PDF/DOCX 3종이지만 staged delivery를 따른다.

1. Canonical Markdown을 먼저 만들고 검증한다.
2. 사용자가 Markdown을 승인한다.
3. 승인된 Markdown으로 PDF를 만들고 render/parity QA를 거친다.
4. 사용자가 PDF를 검토한다.
5. 같은 승인 Markdown으로 DOCX를 만들고 QA한다.
6. 세 형식 전체를 최종 교차검증한다.

자세한 규칙은 `references/artifact-rules.md`를 따른다.

## 필수 Reference

- `references/source-priority.md`
- `references/evidence-audit.md`
- `references/interview-question-design.md`
- `references/personalized-answer-workshop.md`
- `references/coverage-verification.md`
- `references/technical-coverage.md`
- `references/company-research.md`
- `references/academy-interview-baseline.md`
- `references/terminology-map.md`
- `references/pronunciation-policy.md`
- `references/artifact-rules.md`
- `references/question-answer-contract.md`
- `references/spoken-answer-gate.md`

## 권장 실행 구조

### 범용 모드

1. Universal Core
2. Resume / Project Defense
3. Academy Baseline Questions
4. Additional Generic Questions
5. Project terminology bridge
6. Mock Interview
7. Interview-eve review

### 회사별 모드

1. Generic Canonical Coverage 전체
2. Company Overlay
3. S+/S/A/B Priority Map
4. Company motivation / role fit
5. Generic + company-specific mock interview
6. Interview-eve one-page review

## 최종 검증 체크리스트

- [ ] 회사별 모드라면 공고와 공식 회사 정보 교차확인
- [ ] 실제 제출 지원서와 프로젝트 근거 사용
- [ ] 팀 프로젝트 기능과 개인 구현 구분
- [ ] 학원 질문/prompt 대표 문구 source-exact 또는 안전한 semantic dedup 적용
- [ ] Semantic merge된 raw source traceability 100%
- [ ] 학원 기술답변 검증 없이 복사하지 않음
- [ ] 회사별로 S+/S/A/B 우선순위 재산정
- [ ] Academy Required Pool 전체를 Coverage에서 누락하지 않음
- [ ] 범용 모드도 Resume / Project Defense + Universal Web Developer Core + Additional Generic Questions 포함
- [ ] 모든 개인화 질문 collaboration 상태 확정
- [ ] `면접에서 이렇게 답하기`가 Candidate Voice
- [ ] Spoken Interview Coherence Gate 독립 의미 검토 PASS
- [ ] Causal Attribution Gate PASS
- [ ] Narrative Role Allocation PASS
- [ ] 새 전문용어 즉시 설명
- [ ] pronunciation coverage 완료
- [ ] Full Coverage Ledger 누락 0
- [ ] Claim Defense Matrix 과장 0
- [ ] user-facing 내부 workflow ID/state/ledger/validator metadata 노출 0
- [ ] Canonical Markdown 사용자 승인
- [ ] PDF render/parity QA + 사용자 PDF 검토
- [ ] DOCX typography/parity/render QA
- [ ] stale derivative 없음
- [ ] 최종 cross-artifact verification PASS
