---
title: 2026-08-03 LangGraph StateGraph와 조건부 라우팅
created: 2026-08-05
updated: 2026-08-05
type: summary
tags: [python, curriculum, study-log]
sources:
  - raw/KoreaICT/12. LLM/2026.08.03(월)/2026.08.03(월).md
  - raw/KoreaICT/12. LLM/2026.08.03(월)/첨부파일/Pasted image 20260803094044.png
  - raw/KoreaICT/12. LLM/2026.08.03(월)/첨부파일/Pasted image 20260803094245.png
  - raw/KoreaICT/12. LLM/교육 자료/LLM(이론).pdf
status: growing
confidence: high
---

# 2026-08-03 LangGraph StateGraph와 조건부 라우팅

## 한 줄 요약

[[entities/langchain|LangChain]]의 순차 pipeline 관점에서 출발해 [[entities/langgraph|LangGraph]]의 `State`·`Node`·`Edge`를 배우고, 로그인 성공 여부와 장바구니 상태에 따라 실행 경로가 달라지는 `StateGraph`를 코드로 구성한 날이다.

## 커리큘럼 위치

- 이전 [[summaries/2026-07-31-youtube-caption-summary-keyword-analysis|07-31]]까지는 검색·자막·요약·키워드 분석 단계를 순서대로 연결했다.
- 이날은 한 방향 pipeline에서 조건에 따라 다음 작업을 고르는 graph workflow로 관점을 확장했다.
- 다음 [[summaries/2026-08-04-travel-agent-supervisor-planner|08-04]]에는 같은 graph 구조를 Travel Agent의 Supervisor·Planner와 공유 State에 적용했다.

## 교재 도식에서 읽은 핵심

첫 번째 첨부는 입력 `3`이 `+5 → ×4 → -20`을 순서대로 통과하는 LCEL 비유다. 두 번째 첨부는 서울·대전·부산을 Node로, 도시 사이 이동을 Edge로 표현한 graph 입문 도식이다. 둘 다 실행 화면이 아니라 수업 개념을 설명하는 교육 그림이다.

교재 표에는 공유 데이터 영역이 `Stage`로 적혀 있지만 날짜 노트는 이를 오타로 교정했다. LangGraph에서 사용하는 용어는 `State`다. ^[raw/KoreaICT/12. LLM/2026.08.03(월)/2026.08.03(월).md]

## 로그인·상품 조회 분기 실습

### 파일별 책임

| 파일 | 책임 |
|---|---|
| `state.py` | `login_success`, `has_cart`, `logs`를 가진 `TypedDict` State 선언 |
| `nodes.py` | login·search·payment·recommend·logout 작업과 log 추가 |
| `routers.py` | State를 읽어 다음 경로 key 반환 |
| `graph.py` | Node·Edge·Conditional Edge를 등록하고 graph compile |
| `ui.py` | 로그인·장바구니 checkbox 입력 |
| `flow_main.py` | 초기 State 생성, `graph.invoke()`, 실행 log 표시 |

### 코드상 예상 경로

1. `START`에서 `login` Node로 이동한다.
2. `login_router`가 `login_success`를 읽는다.
   - `False`: `logout → END`
   - `True`: `search`로 진행
3. `cart_router`가 `has_cart`를 읽는다.
   - `True`: `payment → logout → END`
   - `False`: `recommend → logout → END`

이 경로는 `add_conditional_edges()`의 mapping과 Node 연결을 읽어 재구성한 것이다. 날짜 폴더에는 실제 checkbox 선택별 Streamlit 화면이나 `logs` 출력이 없으므로 세 경로가 실행됐다고 단정하지 않는다.

## State와 실행 흐름

`StateGraph(State)`는 graph가 공유할 data 모양을 받는다. 각 Node는 같은 State의 `logs` list에 자신의 작업을 추가하고 State를 반환한다. Router는 업무를 실행하는 Node가 아니라 현재 State를 읽어 mapping key를 반환하는 판단 함수다.

`compile()`은 Node와 Edge 설계를 실행 가능한 graph 객체로 바꾸고, `invoke(state)`가 실제 입력 State로 graph를 실행한다. 자세한 책임은 [[concepts/langgraph-stategraph-routing|LangGraph StateGraph와 조건부 라우팅]]에서 이어서 정리한다.

## 카페 예제와 실제 구현의 경계

`랭그래프 샘플.txt` 구간은 카페 주문의 분기·반복·추천·재고·예산·Supervisor 패턴을 제안하는 생성형 AI 답변이다. 아이디어와 폴더 구조는 기록됐지만 실제 카페 파일이나 실행 결과는 날짜 폴더에 없다.

원본의 `python` fence 7개 가운데 로그인 분기 실습 6개는 AST parse를 통과했다. 카페 제안 fence 1개는 자연어·화살표·도식이 섞인 설명문이므로 Python 문법으로는 parse되지 않는다. 이를 카페 application 구현 증거로 사용하지 않는다.

## 다음 날 준비

오전 후반에는 Travel Agent 실습을 위해 공공데이터포털의 날씨·항공 운항 API를 확인하고 환경변수에 key를 넣는 절차를 기록했다. 원본에는 실제 key 값이 없고 placeholder만 있다. 신청·key 발급·API 호출 성공 화면도 없어 준비 절차와 완료 상태를 구분한다.

## 헷갈린 점 / 질문

- 수업의 LangChain 그림은 순차 pipeline을 설명하는 비유다. 이를 “LangChain으로는 어떤 분기도 절대 만들 수 없다”는 일반 명제로 확대하지 않는다.
- `State`는 graph의 공유 data이고 `st.session_state`는 Streamlit rerun 사이 UI data를 보존하는 저장소다.
- Router의 반환값은 `Routing_Table`의 key와 맞아야 실제 Node로 연결된다.
- `compile()` 성공과 외부 API·LLM·Streamlit까지 포함한 application 실행 성공은 다르다.
- graph가 반복 Edge를 가질 수 있다는 설명과 실제 loop를 구현했다는 증거는 다르다. 이날 코드에는 조건 분기는 있지만 loop 구현은 없다.

## 관련 페이지

- [[entities/langgraph|LangGraph]]
- [[concepts/langgraph-stategraph-routing|LangGraph StateGraph와 조건부 라우팅]]
- [[concepts/langchain-lcel-output-parser|LangChain LCEL과 Output Parser]]
- [[entities/langchain|LangChain]]
- [[entities/streamlit|Streamlit]]
- [[summaries/2026-08-04-travel-agent-supervisor-planner|2026-08-04 Travel Agent Supervisor와 Planner]]

## 출처

- `raw/KoreaICT/12. LLM/2026.08.03(월)/2026.08.03(월).md`
- `raw/KoreaICT/12. LLM/2026.08.03(월)/첨부파일/Pasted image 20260803094044.png`
- `raw/KoreaICT/12. LLM/2026.08.03(월)/첨부파일/Pasted image 20260803094245.png`
- `raw/KoreaICT/12. LLM/교육 자료/LLM(이론).pdf` 84, 204~206쪽
