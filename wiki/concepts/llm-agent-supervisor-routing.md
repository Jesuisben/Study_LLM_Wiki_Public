---
title: LLM Agent Supervisor와 작업 라우팅
created: 2026-08-05
updated: 2026-08-11
type: concept
tags: [python, project]
sources:
  - raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md
  - raw/KoreaICT/12. LLM/교육 자료/LLM(실습).pdf
  - raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/graph/workflow.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json
status: growing
confidence: high
---

# LLM Agent Supervisor와 작업 라우팅

## 정의

Supervisor pattern은 여러 전문 Agent가 있는 workflow에서 현재 State와 작업 이력을 보고 다음 담당 Agent를 선택하는 조정 방식이다. 선택 결과가 실제 실행으로 이어지려면 graph Router와 Conditional Edge가 그 결과를 소비해야 한다.

## 왜 중요한가

출장 준비처럼 계획·조사·비용 계산·결과 전달이 이어지는 작업을 한 prompt에 모두 넣으면 단계별 입력·출력과 실패 지점을 추적하기 어렵다. Supervisor는 “다음에 누가 일할지”를 결정하고, 각 전문 Agent는 자신의 결과만 State에 남기도록 책임을 나눌 수 있다.

## Travel Agent의 역할 구분

| 역할 | 책임 | 08-04 구현 상태 |
|---|---|---|
| Supervisor | State·task history를 읽고 다음 Agent 선택 | 함수와 structured Task 생성 code 작성 |
| Planner | UI 출장 정보를 유지하며 plan summary 보완 | 함수와 graph Node 작성 |
| Research | 항공·호텔·날씨 조사 | 역할·State·data model 자리만 준비 |
| Executor | 선택 결과와 비용으로 최종 보고서 생성 | 역할·State·data model 자리만 준비 |
| Communicator | 최종 결과를 사용자에게 전달 | 역할 설명과 file 자리만 준비 |

교재는 다섯 역할의 전체 설계를 보여 주지만, 날짜 원본에서 Agent 함수와 Node까지 확인되는 범위는 Supervisor와 Planner다.

## Supervisor의 입력과 출력

Supervisor prompt는 `messages`와 `task_history`를 입력으로 받고 하나의 Agent와 선택 이유를 요구한다. `model.with_structured_output(Task)`는 자유 text 대신 `agent`, `description`, `done`, `done_at` field를 가진 Pydantic 객체를 받도록 구성한다.

생성된 Task는 history에 추가되고 `supervisor_router()`는 마지막 Task의 `agent`를 반환한다. 이 반환값이 routing table과 연결될 때 다음 Agent Node가 실제로 선택된다.

## Planner의 책임

Planner는 UI가 정한 출발지·목적지·날짜·항공/호텔/날씨 필요 여부를 prompt에 넣는다. LLM은 `TripPlan` schema로 `summary`를 보완하고, code는 변경하면 안 되는 입력 field를 기존 값으로 다시 덮어쓴다. 이후 마지막 Task를 `done=True`로 표시한다.

이는 model이 모든 field를 마음대로 바꾸도록 두지 않고 application code가 보존할 data를 다시 통제하는 예다.

## 선택과 실행 사이의 현재 단절

08-04 `workflow.py`는 Supervisor 다음에 Planner로 가는 고정 Edge를 등록한다. `supervisor_router()`를 `add_conditional_edges()`에 넘기지 않았기 때문에 다음 문제가 남는다.

1. Supervisor가 `research`를 선택해도 graph는 Planner로 간다.
2. Supervisor의 Task와 실제 실행 Node가 달라질 수 있다.
3. Research·Executor·Communicator Node가 아직 없어 전체 순환을 구성할 수 없다.

따라서 이날은 Supervisor의 선택 logic과 Planner 실행 골격을 작성한 단계이며, 동적 다중 Agent routing 완료로 표현하지 않는다.

## 08-05 고정 Agent pipeline으로의 확장

08-05에는 Research·Executor·Communicator Node가 추가돼 graph가 다음 순서로 확장됐다.

```text
START → supervisor → planner → research → executor → communicator → END
```

이는 전날보다 더 많은 전문 Agent가 실제 graph에 연결된 진전이다. 그러나 `supervisor_router()`와 Conditional Edge는 여전히 최종 `workflow.py`에 없으므로 Supervisor가 선택한 Agent와 무관하게 모든 Node가 고정 순서로 실행된다.

보존된 JSON은 이 차이를 구체적으로 보여 준다. `task_history`에는 Supervisor가 선택한 `planner` Task 하나만 있지만 message와 결과에는 Research·Communicator 실행 흔적과 최종 보고서가 함께 남아 있다. Research·Executor·Communicator도 새로운 Task를 만들지 않고 같은 `task_history[-1]`을 완료 처리하므로 Agent별 작업 이력으로는 불완전하다. ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/graph/workflow.py] ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json]

Agent 사이 field 전달은 [[concepts/llm-agent-state-data-flow|LLM Agent State 기반 단계별 데이터 전달]]이 맡는다. Supervisor routing은 “다음 Node 선택”, State data flow는 “각 Node가 무엇을 읽고 쓰는가”라는 서로 다른 축이다.

## Structured Output과 Function Calling의 차이

- Structured Output: model 답을 `Task`나 `TripPlan` schema로 받는다.
- Function Calling: model이 application에 등록된 외부 함수를 선택하고 arguments를 제안한다.
- Graph Routing: Router 결과를 Edge mapping에 적용해 다음 Node를 고른다.

세 방식은 함께 쓸 수 있지만 서로 자동으로 대체하지 않는다. `with_structured_output(Task)`만 호출해도 항공 API가 실행되거나 LangGraph가 선택 Agent로 이동하는 것은 아니다.

## 완료 조건

1. 각 Agent의 input/output State field가 정의된다.
2. Supervisor가 허용된 Agent 중 하나를 구조화해 반환한다.
3. Router가 선택 결과를 읽는다.
4. Conditional Edge가 모든 선택값을 실제 Node에 mapping한다.
5. 선택된 Agent가 자신의 State field를 갱신하고 Task를 완료 처리한다.
6. 다음 Supervisor 판단 또는 END로 연결된다.
7. 화면·log·artifact로 실행 경로와 결과를 확인한다.

08-04 원본은 1~2와 Planner 중심 5의 code, 일부 7의 UI/save code를 제공하지만 전체 경로의 실행 artifact는 없다. 08-05는 고정 Agent pipeline의 JSON·log artifact를 제공하지만 3~4의 동적 routing 완료 조건은 충족하지 않는다.

## 자주 헷갈리는 점

- Supervisor는 모든 실무를 직접 하는 Agent가 아니라 다음 작업을 조정하는 역할이다.
- prompt에 순서를 적는 것과 graph Edge가 그 순서를 강제하는 것은 다르다.
- Task history에 기록됐다고 해당 Agent가 실제로 실행됐다는 뜻은 아니다.
- Pydantic validation은 data 모양을 확인하지만 Agent 판단의 업무적 정확성까지 보장하지 않는다.
- 전문 Agent 파일이 존재하거나 설계에 적혀 있어도 Node 등록·Edge 연결·실행 결과가 없으면 완료로 세지 않는다.

## 관련 개념

- [[summaries/2026-08-04-travel-agent-supervisor-planner|2026-08-04 Travel Agent Supervisor와 Planner]]
- [[summaries/2026-08-05-travel-agent-research-executor-communicator|2026-08-05 Travel Agent Research, Executor와 Communicator]]
- [[concepts/llm-agent-state-data-flow|LLM Agent State 기반 단계별 데이터 전달]]
- [[concepts/langgraph-stategraph-routing|LangGraph StateGraph와 조건부 라우팅]]
- [[entities/langgraph|LangGraph]]
- [[concepts/langchain-lcel-output-parser|LangChain LCEL과 Output Parser]]
- [[concepts/llm-function-calling-tool-execution|LLM Function Calling과 tool 실행 루프]]
- [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]

## 출처

- `raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md`
- `raw/KoreaICT/12. LLM/교육 자료/LLM(실습).pdf` 79쪽
- `raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md`
- `raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/graph/workflow.py`
- `raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json`
