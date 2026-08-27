---
title: LangGraph StateGraph와 조건부 라우팅
created: 2026-08-05
updated: 2026-08-11
type: concept
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.08.03(월)/2026.08.03(월).md
  - raw/KoreaICT/12. LLM/2026.08.03(월)/첨부파일/Pasted image 20260803094044.png
  - raw/KoreaICT/12. LLM/2026.08.03(월)/첨부파일/Pasted image 20260803094245.png
  - raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md
  - raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/graph/workflow.py
  - raw/KoreaICT/12. LLM/교육 자료/LLM(이론).pdf
status: growing
confidence: high
---

# LangGraph StateGraph와 조건부 라우팅

## 정의

LangGraph의 `StateGraph`는 여러 작업 Node가 공유할 State schema를 바탕으로 Node와 Edge를 연결하고, Router가 반환한 값에 따라 다음 Node를 고르는 workflow builder다.

## 왜 중요한가

LLM application이 항상 한 방향으로만 진행되지는 않는다. 로그인 실패면 종료하고, 장바구니가 비었으면 추천하며, 이전 Agent가 끝났으면 다음 역할로 넘어가야 한다. StateGraph는 이 판단을 긴 `if` 묶음에 숨기지 않고 graph의 Node·Edge·Router로 드러낸다.

## 구성요소

| 구성요소 | 책임 | 수업 예 |
|---|---|---|
| State | Node가 함께 읽고 갱신하는 data | 로그인 여부·장바구니 여부·log, Travel Agent의 plan·task history |
| Node | 한 작업을 수행하는 함수 | login, payment, supervisor, planner |
| Edge | 정해진 다음 Node로 이동 | `START → login`, `planner → END` |
| Router | State를 읽고 분기 key 반환 | login 성공/실패, 장바구니 결제/추천 |
| Routing table | key를 실제 Node 이름에 mapping | `success: search`, `fail: logout` |

교재 205쪽의 `Stage`는 날짜 노트에서 오타로 교정됐으며 실제 개념은 `State`다.

## 설계에서 실행까지

1. `TypedDict`나 다른 schema로 State의 field를 정의한다.
2. `StateGraph(State)` builder를 만든다.
3. `add_node()`로 작업 함수에 이름을 붙인다.
4. `add_edge()`와 `add_conditional_edges()`로 이동 규칙을 등록한다.
5. `compile()`로 실행 가능한 graph를 만든다.
6. `invoke(initial_state)` 또는 `stream(initial_state)`으로 실행한다.

`compile()`은 설계를 확정하는 단계다. 이 호출만으로 Node가 실행되거나 외부 API 결과가 생기지 않는다.

## 08-03 조건부 분기

로그인·상품 조회 예제는 두 번 분기한다.

- login 실패 → logout
- login 성공 → search
  - 장바구니 있음 → payment
  - 장바구니 없음 → recommend

모든 경로는 logout 뒤 END로 모인다. Node는 실행 순서를 `logs` list에 추가하고 Router는 boolean field를 읽어 key만 반환한다. 이처럼 “업무 수행”과 “다음 경로 판단”을 나누면 각 책임을 따로 확인할 수 있다.

## 08-04 Agent graph로 확장

Travel Agent는 boolean 대신 message, Task history, Pydantic plan·result를 State에 넣었다. Supervisor와 Planner가 같은 State를 공유하고 `graph.stream()` event를 Streamlit에서 표시하도록 확장했다.

하지만 이날 `workflow.py`는 `START → supervisor → planner → END` 고정 Edge만 사용한다. `supervisor_router()`가 반환한 Agent를 Conditional Edge에 연결하지 않았으므로 Supervisor의 선택은 graph 경로를 바꾸지 못한다. Router 함수의 존재와 실제 graph routing 적용을 구분해야 한다.

## 08-05 전체 고정 경로와 data handoff

08-05에는 Research·Executor·Communicator Node가 추가돼 `START → supervisor → planner → research → executor → communicator → END` 경로가 완성됐다. JSON과 log에는 Planner plan, 항공·날씨 API 및 Dummy 호텔 조사, 최종 Markdown 보고서가 남아 있어 이 고정 경로의 한 실행을 확인할 수 있다.

Node 수가 늘었어도 Conditional Edge는 추가되지 않았다. 따라서 Supervisor가 `planner`를 선택한 보존 실행에서도 Research·Executor·Communicator가 계속 실행된다. 이 사례는 **Node 연결의 완성**과 **Router 선택이 경로를 바꾸는 동적 routing의 완성**이 다르다는 것을 보여 준다. ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/graph/workflow.py]

각 Node가 `TripPlan`, `ResearchResult`, `ExecutionResult`, `final_report`를 넘기는 field-level 책임은 [[concepts/llm-agent-state-data-flow|LLM Agent State 기반 단계별 데이터 전달]]에서 다룬다.

## State 변경 방식

수업 Node는 전달받은 dictionary와 내부 list를 직접 바꾼 뒤 같은 State를 반환한다. 이 방식에서는 어떤 Node가 어떤 field를 수정하는지 책임을 명확히 해야 한다. 특히 UI의 `st.session_state`, LangGraph의 실행 State, JSON으로 저장한 snapshot은 이름이 비슷해도 수명과 저장 위치가 다르다.

## 분기와 반복의 증거 경계

08-03 로그인 예제에는 Conditional Edge가 code로 구현됐다. 같은 원본의 카페 주문 반복·재고·예산 흐름은 생성형 AI가 제안한 설명문이며 실제 loop Edge나 실행 결과가 없다. 따라서 “LangGraph가 loop graph를 표현할 수 있다”는 수업 설명과 “이날 loop를 구현했다”는 주장을 분리한다.

## 자주 헷갈리는 점

- State는 공유 data, Node는 작업, Edge는 이동 규칙이다.
- Router가 반환하는 문자열은 routing table key와 정확히 맞아야 한다.
- Node 이름과 Python 함수 이름은 같을 필요가 없지만 mapping을 추적할 수 있어야 한다.
- graph에 LLM Node가 없으면 LangGraph 자체가 text를 생성하지 않는다.
- `stream()`이 event를 내보내는 것과 Streamlit이 그 event를 화면에 정상 렌더링하는 것은 별도 완료 상태다.

## 관련 개념

- [[summaries/2026-08-03-langgraph-stategraph-conditional-routing|2026-08-03 LangGraph StateGraph와 조건부 라우팅]]
- [[summaries/2026-08-04-travel-agent-supervisor-planner|2026-08-04 Travel Agent Supervisor와 Planner]]
- [[summaries/2026-08-05-travel-agent-research-executor-communicator|2026-08-05 Travel Agent Research, Executor와 Communicator]]
- [[concepts/llm-agent-state-data-flow|LLM Agent State 기반 단계별 데이터 전달]]
- [[entities/langgraph|LangGraph]]
- [[concepts/llm-agent-supervisor-routing|LLM Agent Supervisor와 작업 라우팅]]
- [[concepts/langchain-lcel-output-parser|LangChain LCEL과 Output Parser]]
- [[entities/streamlit|Streamlit]]

## 출처

- `raw/KoreaICT/12. LLM/2026.08.03(월)/2026.08.03(월).md`
- `raw/KoreaICT/12. LLM/2026.08.03(월)/첨부파일/Pasted image 20260803094044.png`
- `raw/KoreaICT/12. LLM/2026.08.03(월)/첨부파일/Pasted image 20260803094245.png`
- `raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md`
- `raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md`
- `raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/graph/workflow.py`
- `raw/KoreaICT/12. LLM/교육 자료/LLM(이론).pdf` 204~206쪽
