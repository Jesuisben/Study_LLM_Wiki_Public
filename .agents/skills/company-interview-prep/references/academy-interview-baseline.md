# Academy Interview Baseline vNext

## Purpose

학원 면접자료는 **무엇을 공부해야 하는지 정하는 실전 질문 baseline**이다. 이 reference의 목적은 질문·prompt coverage, guidance slot coverage, provenance, semantic deduplication을 관리하는 것이다. 기술답변의 사실성 검증과 최종 추천 답변 작성은 이 파일이 아니라 공식 개념·실제 지원서·프로젝트 근거와 다른 reference가 담당한다.

## Scope rule

- 학원자료의 실제 질문 문장과 주제형 prompt를 모두 inventorize한다.
- `범용`, `인성`, `SQL/DB`, `Java/Spring`, `Servlet/JSP/웹`, `UI/UX/JavaScript/React`, `기타 기술/프로젝트`처럼 큰 범주로 분류할 수 있다.
- 질문 문장이 아닌 면접 태도·행동 지침은 Behavioral Guidance로 분리한다.
- 원문을 현대화·합성하지 않는다.

## Academy labels

### `[학원 원문 질문]`
실제 질문 문장으로 존재하는 경우에만 쓴다.

### `[학원 원문 항목]`
질문형 문장은 아니지만 준비 대상으로 명시된 주제형 prompt에 쓴다.

### `[학원 빈출]`
학원자료가 실제 빈출이라고 명시하거나 별도 충분한 근거가 있을 때만 쓴다. 단순히 학원자료에 존재한다는 이유로 빈출이라고 부르지 않는다.

## Academy Coverage Ledger

각 raw source item은 내부적으로 다음 정보를 가진다.

| 필드 | 설명 |
|---|---|
| `source_id` | raw source 위치 식별자 |
| `source_type` | question / prompt / behavioral-guidance |
| `source_exact_text` | 원문 문자열 |
| `source_location` | 파일·페이지·행·셀 등 |
| `attached_guidance` | raw source에 붙은 추천 포인트/주의사항/행동 지침 |
| `semantic_family` | 같은 intent 후보 묶음 |
| `required_components` | 답변에 필요한 구성요소 |
| `required_depth` | 기대 깊이 |
| `route` | PERSONALIZED_COLLABORATIVE / AUTONOMOUS_TECHNICAL |
| `representative_text` | 사용자 교재에 실제 표시할 raw source-exact 대표 원문 |
| `coverage_target` | 어느 학습 단원/질문 카드/답변 카드가 다루는지 |
| `merge_reason` | semantic merge 근거 |

## Semantic Deduplication

다음 셋이 모두 같을 때만 deduplication을 허용한다.

1. **same intent** — 면접관이 묻는 핵심 의도가 같다.
2. **required answer components가 같다** — 답변에 들어가야 할 요소가 같다.
3. **required depth가 같다** — 정의만 묻는지, 원리/실무/프로젝트까지 묻는지가 같다.

예를 들어 `DI가 무엇인가요?`와 `의존성 주입을 설명하세요.`가 같은 깊이와 구성요소라면 semantic family로 합칠 수 있다. 이 경우:

- 새 질문을 합성하지 않는다.
- 실제 raw source wording 중 하나를 `representative_text`로 선택한다.
- 다른 raw source는 Ledger에 traceability를 유지한다.
- attached guidance는 사라지지 않고 답변 slot으로 병합한다.

## Do not merge when meaning would be lost

다음은 표현이 비슷해도 분리한다.

- `DI가 무엇인가요?` vs `DI를 프로젝트에서 어떻게 사용했나요?`
- `인증과 인가의 차이는?` vs `Spring Security에서 인증 흐름을 설명하세요.`
- `React Router가 무엇인가요?` vs `AppRoutes.tsx가 프로젝트에서 무슨 역할인가요?`
- `JPA란?` vs `영속성 컨텍스트란?`
- `SQL JOIN이란?` vs `INNER JOIN과 LEFT JOIN을 언제 구분해 쓰나요?`

## Guidance slot preservation

학원자료의 추천 답변이나 행동 조언은 그대로 복사할 정답이 아니라 **답변에 반영해야 할 slot**으로 본다.

예:

- 회사에서 궁금한 점을 적극적으로 묻기 -> `last_question` slot
- 모르면 추론 과정을 보여라 -> `unknown_answer_behavior` slot
- 야근/출장 답변에서 현실적인 태도 -> `work_condition_stance` slot
- 지원동기에서 홈페이지/공고 조사 반영 -> `company_research_evidence` slot

Ledger는 각 guidance가 어느 카드/단원에서 반영되었는지 추적한다. raw guidance가 semantic duplicate 질문에 붙어 있으면 대표 질문의 answer component로 병합하되 source traceability를 유지한다.

## Coverage audit

범용 모드:

```text
Generic Canonical Coverage
= Academy Required Pool
∪ Resume / Project Defense
∪ Universal Web Developer Core
∪ Additional Generic Questions
```

회사별 모드:

```text
Company Coverage
= Generic Canonical Coverage
∪ Company Overlay
```

최종 audit에서는 각 raw source item이 정확히 다음 중 하나여야 한다.

- direct covered
- semantic covered with representative raw wording
- legitimate deferred (예: 회사 정보가 없어 company-specific answer를 지금 확정할 수 없음)

`silent omitted`, `merged but guidance lost`, `synthetic representative question`이 있으면 실패다.

## Allowed omission

다음만 정당한 omission 후보가 될 수 있다.

- 문자 그대로 중복된 source row이며 별도 guidance가 전혀 없음
- 사용자 개인정보·민감정보로 출력하면 안 되는 내부 식별값
- 실제 면접 대비와 무관한 문서 장식/페이지 번호/헤더

질문 자체가 어렵거나 낡아 보인다는 이유로 삭제하지 않는다. 낡은 답변은 **검증해서 고치되 질문은 유지**한다.

## Release gate

- raw 질문/prompt inventory 100%
- 각 질문 semantic family/route 결정 완료
- 대표 질문은 raw source-exact
- merged source traceability 100%
- attached guidance slot coverage 100%
- 질문과 기술답변 사실성 분리
- Academy 질문이 S+/S/A/B 때문에 삭제되지 않음
- user-facing 교재에는 opaque internal IDs를 숨김
