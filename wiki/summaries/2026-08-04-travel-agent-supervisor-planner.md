---
title: 2026-08-04 Travel Agent Supervisor와 Planner
created: 2026-08-05
updated: 2026-08-11
type: summary
tags: [python, project, curriculum, study-log]
sources:
  - raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md
  - raw/KoreaICT/12. LLM/교육 자료/LLM(실습).pdf
status: growing
confidence: high
---

# 2026-08-04 Travel Agent Supervisor와 Planner

## 한 줄 요약

항공·날씨·호텔 Tool, Pydantic data model, 공유 State, Streamlit 입력 화면을 먼저 만든 뒤 Supervisor와 Planner를 [[entities/langgraph|LangGraph]]에 연결해 Travel Agent의 첫 실행 경로를 구성한 날이다.

## 커리큘럼 위치

- 이전 [[summaries/2026-08-03-langgraph-stategraph-conditional-routing|08-03]]에는 boolean State를 읽어 결제·추천으로 나뉘는 작은 graph를 만들었다.
- 이날은 출장 요청이라는 더 큰 domain을 Tool·Model·State·UI·Agent·Graph 계층으로 분리했다.
- 날짜 원본에서 확인되는 Agent 구현은 Supervisor와 Planner까지다. Research·Executor·Communicator는 역할과 State field가 준비됐지만 이날의 실행 Node에는 포함되지 않았다.
- 다음 [[summaries/2026-08-05-travel-agent-research-executor-communicator|08-05]]에는 Research·Executor·Communicator와 결과 UI·JSON 저장을 연결해 한 번의 실행 artifact를 남겼다. ^[raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md]

## 프로젝트 구조와 작성 순서

| 단계 | 주요 파일 | 역할 |
|---|---|---|
| 외부 정보 | `constants.py`, `airport_api.py`, `weather_api.py`, `hotel_api.py` | 공항 code, 항공·날씨 request, dummy 호텔 목록 |
| data model | `task.py`, `trip_plan.py`, `flight_info.py`, `hotel_info.py`, `weather_info.py` 등 | Agent task와 출장·조사·실행 결과 schema |
| 공유 State | `state.py` | messages·task history·출장 계획·조사/실행 결과·최종 보고서 |
| UI | `input_view.py`, `main_view.py`, `main.py` | 출장 입력, State 초기화, 실행 button |
| Agent | `supervisor.py`, `planner.py` | 다음 Agent 선택과 출장 plan summary 보완 |
| Graph | `workflow.py`, `graph_runner.py`, `graph_loader.py` | Node 연결, graph stream, model·graph cache |
| 저장 | `file_utils.py` | State 일부를 timestamp JSON으로 저장하도록 작성 |

교재 79쪽은 Supervisor·Planner·Research·Executor·Communicator의 역할과 `state.py`, `workflow.py`, Pydantic model, Tool, file utility 구성을 Travel Agent의 전체 설계로 보여 준다. 날짜 원본은 이 설계 중 08-04에 실제로 작성한 22개 파일 구간을 더 구체적으로 기록한다.

## 외부 정보 Tool

### 항공편

공항 이름을 IATA code로 바꾸고 공공 API에 `requests.get()`을 보내 JSON item을 filtering하도록 작성했다. 다만 `departure_date` 인자는 request parameter에 사용되지 않고, API key 조회 변수가 한 번 다른 key 이름으로 설정된 뒤 환경변수 값으로 다시 덮인다. 날짜 폴더에 HTTP status·JSON·최종 항공편 출력은 없다.

### 날씨

지역을 기상청 격자 좌표로 바꾸고 정오 예보의 기온·하늘·습도·강수확률·풍속을 dictionary로 만들도록 작성했다. `raise_for_status()`와 `NO_DATA` 검사는 있지만, 원하는 category가 없을 때 `None`을 숫자 format으로 출력할 가능성은 별도 확인이 필요하다. log file 생성 code는 있으나 실제 `weather_log.txt` artifact는 없다.

### 호텔

실제 Booking API 대신 네 개의 dummy hotel dictionary를 반환한다. 따라서 호텔 결과는 network 조회 구현이 아니라 후속 Agent 연결을 위한 test data다.

## Model과 State

Pydantic `BaseModel`은 `TripPlan`, 항공·호텔·날씨, 조사 결과, 최종 실행 결과의 field와 type을 정의한다. `Task`는 `planner | research | executor | communicator` 중 한 Agent와 설명·완료 여부·완료 시간을 가진다.

LangGraph `State`는 다음 data를 공유하도록 선언됐다.

- `messages`: system·user·AI message history
- `task_history`: Supervisor가 만든 Task와 완료 상태
- `trip_plan`: UI 입력과 Planner 보완 결과
- `research_result`, `execution_result`: 후속 단계 data 자리
- `final_report`: 최종 보고서 자리

Schema가 존재한다는 사실은 해당 data가 실제 API·Agent 실행으로 채워졌다는 뜻이 아니다.

## Supervisor와 Planner

Supervisor는 `messages`와 `task_history`를 prompt에 넣고 `with_structured_output(Task)`로 다음 Agent 선택을 요청한다. 선택 결과를 history와 AI message에 추가하고 `supervisor_router()`는 마지막 Task의 Agent 값을 반환한다.

Planner는 UI에서 받은 출발지·목적지·기간·예약 필요 여부를 유지하면서 LLM이 `summary`만 보완하도록 prompt를 구성한다. `with_structured_output(TripPlan)` 결과를 State에 넣고 현재 Task를 완료 처리한다.

이 책임 분리는 [[concepts/llm-agent-supervisor-routing|LLM Agent Supervisor와 작업 라우팅]]에서 자세히 다룬다.

## Graph와 Streamlit 연결

`workflow.py`는 Supervisor와 Planner Node를 만들고 `START → supervisor → planner → END`로 연결한다. 여기에는 중요한 현재 단계의 경계가 있다.

- `supervisor_router()`는 정의됐지만 graph의 Conditional Edge에 등록되지 않았다.
- 따라서 Supervisor가 어떤 Agent를 선택해도 08-04 graph는 항상 Planner로 이동한다.
- Research·Executor·Communicator Node는 이날 graph에 없다.

Streamlit은 출장 입력을 `TripPlan`으로 만들고 `st.session_state`에 LangGraph State를 보관한다. `st.cache_resource`는 model이 포함된 compiled graph를 재사용하고, `graph.stream()` event의 Node 이름을 placeholder에 표시하도록 작성됐다. State 저장 함수도 호출하지만 실제 browser 화면·JSON file은 보존되지 않았다.

## 실행·artifact 경계

- 원본의 Python fence 22개는 AST parse 22/22를 통과했다.
- 실제 API key·password·secret literal 후보는 없고 환경변수 이름만 있다.
- 날짜 폴더에는 API response, console output, Streamlit screenshot, JSON State file, weather log가 없다.
- `st.success()`, `print("저장 완료")`, test main, `save_state()` 호출은 code에 적힌 동작이며 보존된 성공 결과가 아니다.
- 오후 5~8교시는 “파이널 프로젝트 진행”만 기록돼 있어 세부 학습 내용을 만들지 않는다.

## 헷갈린 점 / 질문

- Supervisor가 Agent를 선택하는 것과 graph가 그 선택을 실제 Edge로 사용하는 것은 별도 단계다.
- `with_structured_output()`은 model output을 schema에 맞춰 받는 방식이고, 외부 항공·날씨 함수를 자동 실행하는 Function Calling과는 다르다.
- `State` type 선언, `st.session_state` 저장, JSON file 저장은 서로 다른 보존 계층이다.
- 실제 API Tool과 dummy Tool을 같은 수준의 외부 조회 결과로 보면 안 된다.
- Python 문법 통과는 import package·credential·network·model 호출 성공을 증명하지 않는다.

## 관련 페이지

- [[entities/langgraph|LangGraph]]
- [[concepts/langgraph-stategraph-routing|LangGraph StateGraph와 조건부 라우팅]]
- [[concepts/llm-agent-supervisor-routing|LLM Agent Supervisor와 작업 라우팅]]
- [[concepts/llm-agent-state-data-flow|LLM Agent State 기반 단계별 데이터 전달]]
- [[concepts/langchain-lcel-output-parser|LangChain LCEL과 Output Parser]]
- [[entities/streamlit|Streamlit]]
- [[entities/openai-api|OpenAI API]]
- [[concepts/python-external-data-collection-pipeline|Python 외부 데이터 수집 파이프라인]]

## 출처

- `raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md`
- `raw/KoreaICT/12. LLM/교육 자료/LLM(실습).pdf` 79쪽
