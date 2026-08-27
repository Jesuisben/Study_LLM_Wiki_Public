---
title: 2026-08-05 Travel Agent Research, Executor와 Communicator
created: 2026-08-11
updated: 2026-08-11
type: summary
tags: [python, project, curriculum, study-log]
sources:
  - raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/agents/research.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/agents/executor.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/agents/communicator.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/graph/workflow.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/ui/result_view.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/ui/graph_runner.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/utils/file_utils.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/agent_history.txt
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/weather_log.txt
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/document/Travel Agent 작업 순서.docx
status: growing
confidence: high
---

# 2026-08-05 Travel Agent Research, Executor와 Communicator

## 한 줄 요약

전날 만든 Supervisor·Planner 골격에 Research·Executor·Communicator를 차례로 연결하고, `TripPlan → ResearchResult → ExecutionResult → final_report`를 Streamlit 화면과 JSON으로 이어 Travel Agent의 한 번의 실행 결과를 보존한 날이다.

## 커리큘럼 위치

- 이전 [[summaries/2026-08-04-travel-agent-supervisor-planner|08-04]]에는 외부 Tool·Pydantic model·State·UI를 준비하고 Supervisor와 Planner까지만 graph에 연결했다.
- 이날은 조사 결과를 모으고, 첫 결과의 비용을 계산하고, LLM 보고서를 생성하는 세 Agent를 추가했다.
- 오전 수업 뒤에는 강사가 제공한 최종 `travel_agent` 폴더로 전체 파일을 교체했다. 날짜 MD의 단계별 code와 `교육 자료/최종 코드 파일/travel_agent/`의 최종 판본을 같은 파일로 간주하지 않는다.
- 오후 4~8교시는 “파이널 프로젝트 진행”만 기록돼 있고 이번 ingest 범위에서도 제외했으므로 세부 학습 내용을 만들지 않는다.

## 오전 작성 순서

| 단계 | 주요 파일 | 이날 추가된 책임 |
|---|---|---|
| 출장 계획 표시 | `trip_plan_view.py`, `result_view.py`, `main_view.py` | 입력된 `TripPlan`을 표와 요약으로 출력 |
| 조사 | `research.py`, `workflow.py` | 항공·호텔·날씨 Tool 결과를 `ResearchResult`로 결합 |
| 조사 결과 UI | `flight_view.py`, `hotel_view.py`, `weather_view.py` | 항공·호텔 선택 상자와 날씨 정보 표시 |
| 실행 결과 | `executor.py` | 첫 항공편·첫 호텔과 날씨를 골라 비용 계산 |
| 최종 전달 | `communicator.py`, `result_view.py` | LLM으로 Markdown 보고서를 만들고 화면에 출력 |
| 실행·저장 | `graph_runner.py`, `file_utils.py` | Node event 표시, Session State 갱신, JSON snapshot 저장 |

날짜 MD에는 이 순서의 Python code fence 13개가 있고 모두 AST 문법 검사를 통과했다. 강사 최종 폴더의 Python 파일은 빈 `__init__.py`를 포함해 38개이며 모두 AST parse를 통과했다. 문법 통과는 package·credential·network·전체 UI 재실행 성공을 뜻하지 않는다. ^[raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md]

## Agent 사이의 데이터 흐름

| Agent | 읽는 값 | 쓰는 값 | 핵심 동작 |
|---|---|---|---|
| Planner | UI가 만든 `TripPlan` | 보완된 `TripPlan` | 고정 입력은 보존하고 LLM이 `summary` 작성 |
| Research | `TripPlan` | `ResearchResult` | 항공 API·Dummy 호텔·날씨 API 결과 결합 |
| Executor | `ResearchResult` | `ExecutionResult` | 첫 항공편과 첫 호텔을 선택해 비용 합산 |
| Communicator | `TripPlan`, `ExecutionResult` | `final_report`, `messages` | LLM으로 Markdown 출장 보고서 생성 |

이 흐름의 field 책임과 저장층 차이는 [[concepts/llm-agent-state-data-flow|LLM Agent State 기반 단계별 데이터 전달]]에서 이어서 정리한다.

## 최종 Graph와 Supervisor의 실제 역할

최종 `workflow.py`는 다음 고정 Edge를 등록한다.

```text
START → supervisor → planner → research → executor → communicator → END
```

Supervisor는 structured `Task`를 생성하지만 `supervisor_router()`는 이 graph의 Conditional Edge에 연결되지 않는다. 보존 JSON에서도 Supervisor가 선택한 Task는 `planner` 하나뿐인데 뒤의 Research·Executor·Communicator가 모두 실행됐다. 따라서 이날 완성된 것은 **고정 순차 Agent pipeline**이며 Supervisor 선택에 따른 동적 multi-agent routing은 아니다. ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/graph/workflow.py] ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json]

## 보존된 실행 근거

### JSON State snapshot

`20260805115437.json`에는 다음 결과가 함께 남아 있다.

- System·Human·Supervisor·Research·최종 보고서 message 5개
- 완료된 `planner` Task 1개
- 김포→제주, 2026-08-05~08, 항공·호텔·날씨가 모두 필요한 `TripPlan`
- 항공편 8개, Dummy 호텔 4개, 제주 날씨 1개의 `ResearchResult`
- 항공 12,345원과 호텔 360,000원을 합친 372,345원의 Markdown 최종 보고서

이는 한 실행에서 Planner·Research·Communicator 결과와 최종 보고서가 저장됐다는 물리 artifact다. 다만 `save_state()`가 `execution_result`를 JSON key에 넣지 않으므로 계산 중간 객체 자체는 snapshot에 없다. 최종 보고서의 비용은 코드와 저장된 입력값을 통해 교차 확인할 수 있다. ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/utils/file_utils.py] ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json]

### API와 실행 log

- `agent_history.txt`에는 Planner 결과, Research 실행, 항공 API의 filtering 전 10건·후 8건, Dummy 호텔 호출, JSON 저장 경로가 남아 있다.
- `weather_log.txt`에는 제주 단기예보 API의 HTTP 200, `resultCode 00`, `NORMAL_SERVICE`와 12시 예보값이 남아 있다.
- 37개의 `.pyc`는 해당 module들이 한 Python 3.11 환경에서 import·compile된 물리 흔적이다. 각 business path의 성공이나 현재 재실행 가능성까지 증명하지는 않는다.

API key 실제 값은 최종 코드에 없고 환경변수 이름과 조회 code만 있다. 이번 ingest에서도 secret 값을 Wiki에 옮기지 않았다.

## 구현상 남은 연결 문제

### Supervisor Task history

Supervisor는 `planner` Task 하나를 만들었고 이후 Agent들은 모두 `task_history[-1]`의 같은 Task를 완료 처리한다. 따라서 JSON의 Task 1개만으로 네 전문 Agent의 개별 선택·완료 이력을 나타낼 수 없다.

### UI 선택과 Executor 선택

항공·호텔 `selectbox`는 graph 실행이 끝난 뒤 결과 화면에서 선택된다. Executor는 그 UI 선택을 받지 않고 각각 list의 첫 항목을 사용한다. 화면에서 다른 항공편이나 호텔을 선택해도 현재 최종 보고서 계산에는 반영되지 않는다.

### 가격과 조회 조건

- 항공 API mapping에는 가격 field가 없어 `FlightInfo.price`의 기본값 12,345원이 사용됐다. 이는 실제 운임이 아니다.
- `departure_date`는 항공 함수 인자로 받지만 API request parameter에 사용되지 않는다.
- 호텔 4개와 숙박 총액은 실제 Booking API 결과가 아니라 고정 Dummy data다.

이 경계 때문에 “실제 예약 가능한 출장 서비스 완성”이나 “Supervisor가 상황별 Agent를 선택하는 system 완성”으로 확대하지 않는다.

## 판본과 artifact 경계

- 날짜 MD의 13단계 code는 수업 중 작성 과정을 보여 준다.
- 최종 코드 폴더는 수업 말미에 전체 교체된 강사 판본이며 logging, `AgentType`, 호텔 선택 UI 같은 차이가 추가돼 있다.
- `graph/workflow.py`는 `workflow03.txt`와 byte 단위로 같지만 `main_view.py`와 `result_view.py`는 각 `_03.txt` snapshot 이후 소규모 변경이 있다.
- `document/콘솔 출력 결과.txt`에는 `chapter08` 경로와 다른 data 모양의 이전 판본 output이 섞여 있어 08-05 최종 실행의 근거로 사용하지 않았다.
- `Travel Agent 작업 순서.docx`는 전체 설계·코드 설명 자료다. 그 안의 Booking.com API 설명보다 실제 최종 `hotel_api.py`의 Dummy 구현을 현재 판본 판단에서 우선한다.

## 헷갈린 점 / 질문

- Agent 파일이 모두 존재하는 것과 Supervisor가 그 Agent를 동적으로 선택하는 것은 다르다.
- 실제 항공·날씨 API와 Dummy 호텔을 같은 수준의 실시간 외부 조회로 보면 안 된다.
- Streamlit 선택값을 화면에 표시하는 것과 그 값을 Executor 계산에 전달하는 것은 별도 연결이다.
- `st.session_state`, LangGraph State, JSON snapshot은 저장 시점·수명·포함 field가 서로 다르다.
- 최종 보고서가 생성됐다는 사실은 그 안의 가격이 실제 예약 가격이라는 뜻이 아니다.

## 관련 페이지

- [[summaries/2026-08-04-travel-agent-supervisor-planner|2026-08-04 Travel Agent Supervisor와 Planner]]
- [[concepts/llm-agent-state-data-flow|LLM Agent State 기반 단계별 데이터 전달]]
- [[concepts/llm-agent-supervisor-routing|LLM Agent Supervisor와 작업 라우팅]]
- [[concepts/langgraph-stategraph-routing|LangGraph StateGraph와 조건부 라우팅]]
- [[entities/langgraph|LangGraph]]
- [[entities/streamlit|Streamlit]]
- [[concepts/python-external-data-collection-pipeline|Python 외부 데이터 수집 파이프라인]]
- [[entities/openai-api|OpenAI API]]

## 출처

- `raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md`
- `raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/`
- 강사 최종 코드 중 본문 frontmatter에 열거한 Agent·Graph·UI·저장 code와 JSON·log·DOCX를 직접 대조했다.
