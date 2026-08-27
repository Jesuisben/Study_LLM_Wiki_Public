---
title: LLM Agent State 기반 단계별 데이터 전달
created: 2026-08-11
updated: 2026-08-11
type: concept
tags: [python, project]
sources:
  - raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/state.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/models/trip_plan.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/models/research_result.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/models/execution_result.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/agents/research.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/agents/executor.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/agents/communicator.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/graph/workflow.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json
status: growing
confidence: high
---

# LLM Agent State 기반 단계별 데이터 전달

## 정의

LLM Agent State 기반 데이터 전달은 각 Agent가 공유 State 전체를 무작정 수정하는 대신, 앞 단계의 명시적인 data model을 읽고 자기 단계의 결과 model을 채워 다음 Agent에 넘기는 방식이다. 08-05 Travel Agent에서는 `TripPlan → ResearchResult → ExecutionResult → final_report`가 이 계약 역할을 한다.

## 왜 중요한가

여러 Agent가 같은 dictionary를 공유하면 “누가 어떤 field를 만들었는가”, “외부 API 결과와 LLM 결과가 어디서 섞였는가”, “실패했을 때 어느 단계까지 유효한가”를 추적하기 어렵다. 단계별 model을 두면 각 Agent의 입력·처리·출력을 따로 검사하고 UI·저장 계층과의 연결 누락도 찾을 수 있다.

제어 순서 자체는 [[concepts/langgraph-stategraph-routing|LangGraph StateGraph와 조건부 라우팅]]이 담당한다. 이 페이지는 Edge보다 **State field와 data contract가 어떻게 다음 단계로 전달되는지**를 담당한다.

## Travel Agent의 State 계약

| State field | data type | 생성·갱신 주체 | 소비 주체 |
|---|---|---|---|
| `messages` | `List[AnyMessage]` | UI, Supervisor, Research, Communicator | Supervisor, JSON 저장 |
| `task_history` | `List[Task]` | Supervisor와 각 Agent의 완료 처리 | Supervisor, JSON 저장 |
| `trip_plan` | `TripPlan` | UI, Planner | Research, Communicator, UI |
| `research_result` | `ResearchResult` | Research | Executor, 결과 UI |
| `execution_result` | `ExecutionResult` | Executor | Communicator |
| `final_report` | `str` | Communicator | 결과 UI, JSON 저장 |

`State`는 `TypedDict`라서 field 구조를 type hint로 설명하지만 runtime validation을 수행하지 않는다. 내부의 `TripPlan`, `ResearchResult`, `ExecutionResult`, `Task` 등은 Pydantic `BaseModel`이라 객체를 만들 때 field 모양과 type을 검사한다. 이 구분은 “공유 container의 구조”와 “단계별 업무 data의 validation”을 나눈다. ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/state.py]

## 단계별 전달

### 1. UI에서 Planner로

Streamlit 입력은 출발지·목적지·날짜·항공/호텔/날씨 필요 여부를 `TripPlan`으로 만든다. Planner는 LLM structured output으로 `summary`를 보완한 뒤 출발지·목적지·날짜처럼 바꾸면 안 되는 값을 기존 입력으로 다시 덮어쓴다.

### 2. Planner에서 Research로

Research는 `TripPlan`의 boolean option에 따라 필요한 Tool만 호출하고 결과를 다음 model로 묶는다.

- 항공: 공공 API dictionary list → `List[FlightInfo]`
- 호텔: Dummy dictionary list → `List[HotelInfo]`
- 날씨: 공공 API dictionary → `WeatherInfo | None`
- 통합 결과: `ResearchResult`

외부 source가 서로 달라도 다음 Agent는 `ResearchResult`라는 한 계약만 읽는다. 반대로 Pydantic model로 변환됐다고 source의 신뢰 수준까지 같아지는 것은 아니다.

### 3. Research에서 Executor로

Executor는 항공편과 호텔 list의 첫 항목을 선택하고, 없으면 `None`과 비용 0을 사용한다. 선택한 객체·날씨·항공 가격·호텔 총액·합계를 `ExecutionResult`로 만든다.

현재 항공 API mapping에는 price가 없으므로 `FlightInfo` 기본값 12,345원이 들어간다. 호텔은 Dummy data의 `total_price`를 사용한다. 따라서 `ExecutionResult`의 계산 구조는 동작하지만 금액을 실제 예약 견적으로 해석할 수 없다.

### 4. Executor에서 Communicator로

Communicator는 option과 실제 객체 존재 여부를 함께 검사해 prompt section을 구성한다. LLM 응답의 Markdown text를 `final_report`에 넣고 같은 내용을 `AIMessage`로도 추가한다.

보존 JSON에는 항공 12,345원, 호텔 360,000원, 합계 372,345원의 보고서가 남아 있어 이 전달 결과를 확인할 수 있다. 다만 JSON serializer가 `execution_result` field를 저장하지 않으므로 중간 계산 객체는 snapshot에서 빠져 있다. ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json]

## Control flow와 data flow는 다르다

최종 graph는 모든 Agent를 고정 순서로 실행한다.

```text
START → supervisor → planner → research → executor → communicator → END
```

이것은 control flow다. 각 Edge를 통과하며 `trip_plan`, `research_result`, `execution_result`, `final_report`가 채워지는 과정은 data flow다.

08-05 code에서는 Supervisor가 `planner` Task를 하나 만들지만 graph는 그 선택을 읽지 않고 전체 고정 경로를 실행한다. 뒤의 Agent들도 새로운 Task를 만들지 않고 같은 마지막 Task를 완료 처리한다. 따라서 control flow는 다섯 Agent를 통과해도 Task data flow는 Agent별 실행 이력을 정확히 표현하지 못한다.

## UI 선택값이 data flow에 들어오지 않는 문제

항공과 호텔 `selectbox`는 결과 화면에서 사용자가 항목을 고르게 한다. 하지만 Executor는 UI 선택 이전에 list의 첫 항목으로 `ExecutionResult`를 만든다.

```text
현재: Research list → Executor의 첫 항목 → 최종 보고서 → UI selectbox 표시
필요한 연결: Research list → UI 선택 → 선택값을 State에 저장 → Executor 계산
```

즉 화면에 선택 widget이 있다는 사실만으로 선택값이 업무 계산에 사용되는 것은 아니다. State 계약에는 `selected_flight`, `selected_hotel` 같은 field가 없고 Executor input에도 선택값이 없다.

## 세 저장층의 차이

| 저장층 | 수명·목적 | 08-05 역할 |
|---|---|---|
| LangGraph State | 한 graph 실행에서 Node가 공유 | Agent 사이 data 전달 |
| `st.session_state` | Streamlit rerun 사이 application 상태 유지 | 실행 후 State를 화면에 다시 표시 |
| JSON snapshot | process 밖 물리 file | messages·Task·plan·research·report 보존 |

세 저장층에 같은 State 객체가 관여해도 보존 시점과 포함 field가 다르다. JSON에는 `execution_result`가 빠지고, Streamlit Session State는 browser session이 끝난 뒤 영구 보존을 보장하지 않는다.

## 단계별 완료 조건

1. 각 Agent의 입력 field와 출력 field가 명시돼 있다.
2. 외부 dictionary와 LLM output이 단계별 model로 validation된다.
3. 다음 Agent가 앞 단계 output model만 읽는다.
4. UI에서 고른 값이 필요하면 State field에 다시 들어온다.
5. 오류·빈 결과가 다음 Agent가 처리할 수 있는 형태로 표현된다.
6. 영구 저장이 필요한 모든 field가 serializer에 포함된다.
7. 보존 artifact로 실제 field 변화와 최종 결과를 확인한다.

08-05 Travel Agent는 1~3과 일부 7을 실제 code·JSON·log로 확인할 수 있다. UI 선택 재입력과 완전한 snapshot은 4·6에서 남은 문제다.

## 자주 헷갈리는 점

- Pydantic validation은 외부 data의 사실성이나 최신성을 보장하지 않는다.
- State에 field가 선언됐다고 모든 실행에서 값이 채워지는 것은 아니다.
- UI widget의 반환값을 State에 넣지 않으면 다음 Agent는 그 선택을 알 수 없다.
- `messages`와 `task_history`는 서로 다른 이력이다. message가 다섯 개여도 Agent별 Task가 다섯 개라는 뜻은 아니다.
- 최종 보고서 text가 있더라도 그 계산에 쓰인 중간 객체가 JSON에 함께 저장됐다고 가정하면 안 된다.

## 관련 개념

- [[summaries/2026-08-05-travel-agent-research-executor-communicator|2026-08-05 Travel Agent Research, Executor와 Communicator]]
- [[summaries/2026-08-04-travel-agent-supervisor-planner|2026-08-04 Travel Agent Supervisor와 Planner]]
- [[concepts/langgraph-stategraph-routing|LangGraph StateGraph와 조건부 라우팅]]
- [[concepts/llm-agent-supervisor-routing|LLM Agent Supervisor와 작업 라우팅]]
- [[entities/langgraph|LangGraph]]
- [[entities/streamlit|Streamlit]]
- [[concepts/python-external-data-collection-pipeline|Python 외부 데이터 수집 파이프라인]]

## 출처

- `raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md`
- `raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/`의 State·Model·Agent·Graph code와 `data/20260805115437.json`
