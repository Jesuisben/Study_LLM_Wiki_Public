---
title: LangGraph
created: 2026-08-05
updated: 2026-08-11
type: entity
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.08.03(월)/2026.08.03(월).md
  - raw/KoreaICT/12. LLM/2026.08.03(월)/첨부파일/Pasted image 20260803094044.png
  - raw/KoreaICT/12. LLM/2026.08.03(월)/첨부파일/Pasted image 20260803094245.png
  - raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md
  - raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/graph/workflow.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json
  - raw/KoreaICT/12. LLM/교육 자료/LLM(이론).pdf
  - raw/KoreaICT/12. LLM/교육 자료/LLM(실습).pdf
status: growing
confidence: high
---

# LangGraph

## 무엇인가

LangGraph는 LLM Agent와 여러 단계 workflow를 State·Node·Edge로 표현하고 실행하는 graph framework다. 이 위키에서는 2026-08-03에 조건부 분기 실습으로 처음 직접 등장했고, 08-04 Travel Agent의 Supervisor·Planner graph로 확장됐다.

## 이 위키에서의 맥락

[[entities/langchain|LangChain]] 수업은 prompt·model·parser와 검색·document 단계를 pipeline으로 연결했다. LangGraph 수업은 공유 State를 보면서 다음 작업을 선택하거나 이전 Node로 돌아갈 수 있는 control flow를 전면에 둔다.

수업에서는 둘을 “LangChain의 순차 흐름 → LangGraph의 분기 가능한 graph”로 대비했다. 이는 학습용 관점이며 두 library의 모든 기능을 배타적으로 나누는 일반 명제로 확대하지 않는다.

## 핵심 기능 / 특징

- `StateGraph(State)`: 공유 State schema를 사용하는 graph builder
- `add_node(name, function)`: 작업 함수를 Node로 등록
- `add_edge(source, target)`: 고정 이동 경로 등록
- `add_conditional_edges(source, router, mapping)`: Router 반환값에 따른 조건부 경로 등록
- `compile()`: builder를 실행 가능한 graph로 변환
- `invoke(state)`: 한 번의 최종 결과 실행
- `stream(state)`: Node별 event를 순차적으로 받는 실행

각 API의 사용법보다 더 중요한 것은 State field, Node의 변경 책임, Router key, Edge mapping이 서로 맞는지 확인하는 일이다.

## 학습 이력

### 2026-08-03

- `login_success`, `has_cart`, `logs`를 가진 `TypedDict` State를 만들었다.
- login 실패는 logout, 성공은 search로 보내고, 장바구니 유무에 따라 payment·recommend로 나누는 Conditional Edge를 작성했다.
- Streamlit checkbox 입력을 initial State로 바꾸고 `invoke()` 결과의 실행 log를 표시하도록 구성했다.
- 두 첨부 이미지는 LCEL 순차 pipeline과 Node·Edge graph 개념을 설명하는 교육 도식이다.
- 카페의 반복·추천·재고·예산 예제는 생성형 AI 제안문이며 실제 graph 구현이 아니다.

### 2026-08-04

- Travel Agent State를 message·Task history·Pydantic plan/result로 확장했다.
- Supervisor와 Planner를 Node로 등록하고 Streamlit에서 `graph.stream()` event를 표시하도록 작성했다.
- compiled graph를 `st.cache_resource`로 보관했다.
- `supervisor_router()`는 정의됐지만 Conditional Edge에 연결되지 않아 graph는 Supervisor 선택과 무관하게 Planner로 진행한다.

### 2026-08-05

- Research·Executor·Communicator를 Node로 추가하고 `START → supervisor → planner → research → executor → communicator → END` 고정 경로로 확장했다.
- `graph.stream()` 결과를 Streamlit Session State에 반영하고 JSON snapshot을 저장했다.
- 보존 JSON·agent/weather log에서 plan·조사·최종 보고서가 이어진 한 실행을 확인할 수 있다.
- Supervisor Router는 여전히 Conditional Edge에 연결되지 않아 Agent 선택 기반 graph가 아니라 고정 multi-step pipeline이다.
- Node 사이 `TripPlan → ResearchResult → ExecutionResult → final_report` 전달은 [[concepts/llm-agent-state-data-flow|LLM Agent State 기반 단계별 데이터 전달]]에서 별도로 다룬다.

이 학습 이력은 날짜별 작성 과정, 최종 `workflow.py`, 보존 JSON을 함께 대조한 결과다. ^[raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md] ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/graph/workflow.py] ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json]

## 실행·증거 경계

- 08-03 실제 code fence 6개와 08-04 Python fence 22개가 AST parse를 통과했다.
- 08-03 카페 제안 fence는 자연어가 섞여 Python code가 아니다.
- 08-03~04에는 login 분기 browser 화면, Node event output, Travel Agent API response, compiled graph diagram, JSON State artifact가 없다.
- 08-05 최종 코드 폴더에는 JSON·API log·`.pyc` artifact가 있어 고정 Travel Agent 경로의 한 실행은 확인된다.
- 실제 browser screenshot과 compiled graph diagram은 없고, Supervisor 선택 기반 Conditional Edge도 없으므로 UI rendering과 동적 Agent routing 완료까지 확대하지 않는다.

## 자주 헷갈리는 점

- LangGraph State와 Streamlit session state는 같은 저장소가 아니다.
- Node가 많다고 자동으로 multi-agent system이 되는 것은 아니다. 각 Node의 역할과 model/tool 사용을 확인해야 한다.
- Router 함수를 정의하는 것만으로 분기가 생기지 않는다. Conditional Edge에 등록해야 한다.
- graph compile과 graph invocation은 다른 단계다.
- 실행 가능하다는 library 설명과 현재 수업 code의 실행 artifact는 구분한다.

## 관련 개념

- [[summaries/2026-08-03-langgraph-stategraph-conditional-routing|2026-08-03 LangGraph StateGraph와 조건부 라우팅]]
- [[summaries/2026-08-04-travel-agent-supervisor-planner|2026-08-04 Travel Agent Supervisor와 Planner]]
- [[summaries/2026-08-05-travel-agent-research-executor-communicator|2026-08-05 Travel Agent Research, Executor와 Communicator]]
- [[concepts/llm-agent-state-data-flow|LLM Agent State 기반 단계별 데이터 전달]]
- [[concepts/langgraph-stategraph-routing|LangGraph StateGraph와 조건부 라우팅]]
- [[concepts/llm-agent-supervisor-routing|LLM Agent Supervisor와 작업 라우팅]]
- [[entities/langchain|LangChain]]
- [[entities/streamlit|Streamlit]]

## 출처

- `raw/KoreaICT/12. LLM/2026.08.03(월)/2026.08.03(월).md`
- `raw/KoreaICT/12. LLM/2026.08.03(월)/첨부파일/Pasted image 20260803094044.png`
- `raw/KoreaICT/12. LLM/2026.08.03(월)/첨부파일/Pasted image 20260803094245.png`
- `raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md`
- `raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md`
- `raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/graph/workflow.py`
- `raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json`
- `raw/KoreaICT/12. LLM/교육 자료/LLM(이론).pdf` 84, 204~206쪽
- `raw/KoreaICT/12. LLM/교육 자료/LLM(실습).pdf` 79쪽
