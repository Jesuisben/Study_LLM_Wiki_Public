# Question Answer Contract

## Purpose

질문 원문을 보존하면서도 각 질문에 필요한 **answer component**와 **depth**를 명시해 답변 누락과 과적재를 막는다.

## Required slots

Academy question/prompt나 attached guidance가 요구하는 답변 요소는 `required slot`으로 바꾼다.

예:

`프로젝트 맡은파트에 대해서 알려주세요`
`(맡은파트 애기하고 / 보람과 힘든었던 점과 어떻게 극복했는지)`

required slots:
1. 맡은 파트
2. 보람 있었던 점
3. 힘든 점
4. 힘든 점을 어떻게 극복했는지

이 네 항목을 꼬리질문으로 빼서 본답변에서 누락하면 FAIL이다. 반대로 `다시 프로젝트를 한다면?`, `팀원과 역할을 어떻게 나눴나요?`처럼 학원이 본답변에 요구하지 않은 내용은 추가 꼬리질문으로 만들 수 있지만 본답변에 임의 삽입하지 않는다.

## Main Answer Scope

`Main Answer Scope = Literal Question Components ∪ Directly Attached Academy Answer Guidance Slots ∪ Explicit User Additions`

본답변은 이 범위 안에서만 작성한다. 질문 밖 내용이 필요하면 `optional supporting` 근거로 명시하거나 꼬리질문/준비 메모로 이동한다.

## Sentence-to-Slot mapping

ready-to-say answer의 모든 문장은 다음 중 하나에 매핑되어야 한다.

- `required slot`
- 허용된 `optional supporting` 이유/근거

어느 slot에도 매핑되지 않으면 삭제하거나 준비 메모/꼬리질문으로 이동한다.

FAIL 예:

> 팀 전체 기능을 제가 했다고 말하기보다는 제가 맡은 부분과 팀원이 맡은 부분을 구분해서 설명하겠습니다.

이 문장은 `맡은 파트 / 보람 / 힘든 점 / 극복`에 답하지 않는 evidence-process 코칭이므로 Candidate answer에 들어가면 FAIL이다.

## Question types

- `TECHNICAL_DEFINITION`: 정의 -> 왜 필요한지 -> 핵심 의미/동작. 프로젝트 사용은 직접 묻지 않으면 follow-up.
- `TECHNICAL_FLOW`: 시작점 -> 핵심 단계 -> 결과.
- `TECHNICAL_COMPARISON`: A -> B -> 핵심 차이 -> 언제 구분하는지.
- `PERSONAL_OPINION`: 내 답 -> 이유 -> 필요할 때 실제 근거 1개.
- `EXPERIENCE`: 질문/Academy guidance가 요구하는 slot 순서. STAR를 자동 강제하지 않음.
- `COMPOUND`: 질문 속 모든 명시 component가 required slot. `야근과 출장`이면 둘 다 답함.
- `BINARY_PRESSURE`: 기본 질문이 강제선택이 아니면 억지 선택하지 않음. `그래도 하나만` 꼬리질문에서 선택을 처리.
- `COMPANY_DEPENDENT`: 회사 사실 없이는 완성할 수 없는 질문.


## Answer Shape Precedence

`answer_shape`는 좋은 답변을 하나의 고정 문형으로 만들기 위한 값이 아니라 **현재 질문에 맞는 구성 규칙을 선택하기 위한 내부 계약**이다. 언제나 **required slots and Main Answer Scope**가 answer-quality pattern보다 우선한다. `핵심 주장 -> 사례 -> 현재 행동`을 모든 질문에 강제하면 FAIL이다.

기본 shape:

- `DIRECT_ANSWER`: 가능 여부, 조건, 수치, 일정, 희망처럼 질문이 직접 답을 요구할 때 사용한다. 첫 문장에서 답하고 필요한 최소 이유/조건만 붙인다. 질문이 요구하지 않은 사례나 현재 행동을 3단 구조로 강제하지 않는다.
- `BEHAVIORAL_EVIDENCE`: 장점, 가치관, 학습태도, 문제해결 방식처럼 실제 행동 근거가 답의 신뢰도를 결정할 때 사용한다. 기본 흐름은 `핵심 주장/입장 -> 직접 연결된 실제 사례 -> 필요하고 근거가 있을 때 현재의 습관·태도·문제해결 방식`이다. 마지막 요소는 질문 적합성과 근거가 있을 때만 쓴다.
- `EXPERIENCE_SLOT_SEQUENCE`: 경험 질문과 Academy attached guidance가 정한 required slot 순서를 따른다. STAR나 다른 3단/4단 공식을 자동 강제하지 않는다.
- `COMPOUND_SLOT`: 질문의 모든 literal/required component를 빠짐없이 답한다. 한 component를 사례로 치환해 다른 component를 누락하지 않는다.
- `SELF_INTRO_FLEX`: 자기소개는 하나의 중심축으로 독립 완결시키고, 전향 맥락 등은 흐름에 필요할 때만 짧은 bridge로 사용한다.
- 기술 질문은 기존 `TECHNICAL_DEFINITION / TECHNICAL_FLOW / TECHNICAL_COMPARISON`의 구조를 우선하며 behavioral pattern을 적용하지 않는다.

### SELF_CONTAINED_COMPLETENESS

모든 ready-to-say 본답변과 finalized follow-up은 **해당 질문 하나만 실제로 나왔다고 가정해도 필요한 의미가 빠지지 않아야 한다.** `future follow-up`이 나올 것을 전제로 현재 질문의 required context를 빼면 FAIL이다. 다음 질문을 유도할 수 있는 여지는 허용하지만, 후속 질문은 확장 기회일 뿐 현재 답변의 완결성을 대신하지 않는다.

## Collaborative personal answer rule

`PERSONALIZED_COLLABORATIVE` 질문은 `answer_collaboration_status = LOCKED`가 되기 전에는 최종 `면접에서 이렇게 답하기`의 authoritative answer로 승격하지 않는다. 알려진 개인 사실과 승인된 개인 답변은 서로 다른 상태다. `DEFERRED_COMPANY`는 회사 의존 생성 논리를 위한 내부 상태이며 사용자 교재에 상태코드 자체를 출력하지 않는다. Approved Answer Lock / Rejected Phrase Lock은 semantic family 전체에 적용한다.

## Forced-choice rule

압박 꼬리질문이 `하나만 고르세요`이고 사용자 선택이 CONFIRMED면 그 선택을 쓴다. 선택이 UNDECIDED면 `A 선택 시`, `B 선택 시` 두 답변을 제공한다. AI가 사용자의 선택을 창작하면 FAIL이다.

## Company-dependent generic questions

범용 모드에서 회사 정보가 없으면 `READY_TO_SAY` 답변을 위조하지 않는다. `DEFERRED_COMPANY`로 두고 확인 항목과 placeholder template만 제공한다. 이 상태에서는 `면접에서 이렇게 답하기` label을 쓰지 않는다.

회사별 모드에서 실제 회사 자료로 `[회사명]`, `[사업]`, `[지원직무]` 같은 placeholder를 채운 뒤 Candidate Voice Gate를 다시 통과하면 `READY_TO_SAY`로 승격한다.

## User Override

Academy Guidance Binding은 강한 설계 근거지만 사용자의 최신 직접 지시보다 낮다. 사용자가 특정 slot을 명시적으로 빼거나 바꾸면 그 지시를 따른다. Coverage Ledger에는 `user override`를 기록한다.

## Duplicate Guidance Integrity

Semantic merge is allowed only when **intent, literal components, required slots, and required depth are equivalent**. Attached guidance from every merged raw source remains active and traceable internally.

- guidance가 additional required slot을 만들면 그 slot을 잃는 merge는 FAIL이다.
- merged required-slot union이 대표 답변을 과적재하면 억지로 합치지 말고 separate contract variant로 유지한다.
- lexical similarity만으로 merge하지 않는다.
- representative question text는 실제 raw source 중 하나를 source-exact로 사용하며 새 합성 질문을 만들지 않는다.

## Cross-Card Consistency

같은 사람의 같은 사실을 여러 질문에서 다르게 만들지 않는다. 이 규칙은 **사실·입장 consistency**를 지키는 계약이며, 모든 질문을 같은 이야기로 만드는 규칙이 아니다.

- **Personal Answer Ledger**: weakness, strength, overtime, travel, salary, SI/solution, motto, 3/5/10-year direction처럼 개인 사실·선호가 반복되는 주제의 canonical semantic answer를 기록한다.
- **Answer Family Ledger**: 원문 질문은 각각 보존하되 동일/유사 intent의 질문을 semantic family로 연결한다. required slot이 같을 때만 answer body를 공유할 수 있다.

### Narrative Role Allocation

질문별로 `primary narrative role`을 내부적으로 둔다. 같은 사실의 **fact reuse**는 관련 질문에서 허용하며 오히려 Cross-Card Consistency를 지켜야 한다. 그러나 동일한 사례-전개-결론의 **full narrative**를 자기소개·장점·학습태도·전향계기처럼 역할이 다른 여러 질문의 primary story로 반복하면 FAIL이다.

- 각 질문은 자기 required slot과 중심축에 맞는 primary narrative role을 가진다.
- 한 사실이 여러 질문에 필요하면 짧게 재사용할 수 있다.
- 재사용 때문에 기존 Approved Answer Lock의 사실·입장 의미를 바꾸지 않는다.
- narrative diversity를 만들기 위해 사실을 새로 창작하지 않는다. 다른 사례가 없으면 같은 사실을 최소 범위로 재사용하되 질문별 초점과 결론을 분리한다.

required slot이 다르면 같은 family라도 답변을 조정한다. 한 카드 수정 후 같은 family의 다른 카드에 old wording이나 stale 사실이 남아 있으면 FAIL이다. Approved Answer Lock / Rejected Phrase Lock도 family 전체에 적용한다.
