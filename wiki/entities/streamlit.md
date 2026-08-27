---
title: Streamlit
created: 2026-07-31
updated: 2026-08-11
type: entity
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.07.24(금)/2026.07.24(금).md
  - raw/KoreaICT/12. LLM/2026.07.25(토)/2026.07.25(토).md
  - raw/KoreaICT/12. LLM/2026.07.27(월)/2026.07.27(월).md
  - raw/KoreaICT/12. LLM/2026.07.28(화)/2026.07.28(화).md
  - raw/KoreaICT/12. LLM/2026.07.29(수)/2026.07.29(수).md
  - raw/KoreaICT/12. LLM/2026.07.30(목)/2026.07.30(목).md
  - raw/KoreaICT/12. LLM/2026.07.31(금)/2026.07.31(금).md
  - raw/KoreaICT/12. LLM/2026.08.03(월)/2026.08.03(월).md
  - raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md
  - raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/ui/main_view.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/ui/result_view.py
  - raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json
status: growing
confidence: high
---

# Streamlit

## 무엇인가

Streamlit은 Python script에서 입력 widget, text, chart, 상태 message 같은 웹 UI를 구성하는 framework다. 이 위키에서는 2026-07-24 widget·DataFrame/graph 화면에서 처음 직접 등장했고, 07-25 multi-turn Cafe Chatbot, 07-27~28 vector RAG, 07-29~30 검색 application의 공통 UI 계층으로 확장됐다.

## 이 위키에서의 맥락

LLM application은 최종 답변만 보여 주면 검색·크롤링·model 중 어디까지 진행됐는지 알기 어렵다. 이날 실습은 Streamlit 화면에 검색 조건, 검색 결과, URL, 기사 본문, GPT 답변, token 사용량을 단계별로 배치했다. 후반 YouTube 앱도 검색어·결과 개수, 영상 metadata, 자막 다운로드 진행 상태를 같은 방식으로 구성했다.

## 핵심 기능 / 특징

### 페이지와 layout

- `st.set_page_config()`: title, icon, wide layout 설정
- `st.sidebar`: 검색 조건을 main 결과와 분리
- `st.columns()`: token metric이나 영상 정보를 열 단위로 배치
- `st.container()`, `st.expander()`: 영상·기사별 내용을 접고 펼치는 단위로 묶음

### 입력과 실행

- `st.text_input()`: 자유 질문
- `st.selectbox()`: 지역 또는 검색 keyword
- `st.checkbox()`: 뉴스 전용 여부
- `st.slider()`: token 한도와 검색 결과 개수
- `st.button()`: 검색·분석 시작

Streamlit script는 interaction 때 위에서 아래로 다시 실행될 수 있으므로, 대화 이력처럼 rerun 뒤에도 남아야 하는 값은 `st.session_state`에 둔다.

### 진행과 결과 표시

- `st.spinner()`: 검색·기사 수집·자막 다운로드·답변 생성 진행 상태
- `st.text_area()`: DuckDuckGo 원본 결과
- `st.write()`, `st.markdown()`: 기사·영상 metadata
- `st.success()`, `st.info()`, `st.warning()`, `st.error()`: 단계별 상태
- `st.metric()`: prompt/completion/total token 수
- `st.image()`, `st.link_button()`: YouTube thumbnail과 원본 영상 링크

## 학습 이력

### 2026-07-24~25

- 이름·나이·언어 widget과 DataFrame·bar/line chart를 실제 browser 화면으로 확인했다.
- Cafe Chatbot에서 streaming chunk와 두 history 저장층을 사용했고 여러 turn screenshot이 남았다.

### 2026-07-27~29

- 07-27 SQLite→FAISS build/search UI는 code만 있고 화면은 없다.
- 07-28 PDF·Chroma RAG는 검색 문서·거리 score·답변 화면과 전체 chat history 화면이 있다.
- 07-29 DuckDuckGo 검색 UI는 작성됐지만 crawler·LLM이 미완성이고 browser 결과도 없다.

### 2026-07-30

### DuckDuckGo 앱

입력 → 검색 결과 → 링크 → 기사 → GPT 답변 → token 사용량 순서로 한 화면에서 확인하도록 UI 함수를 분리했다. `InMemoryChatMessageHistory`를 `st.session_state`에 넣어 rerun 사이 저장소를 마련했다.

### YouTube 앱

sidebar에서 keyword와 검색 개수를 받고, 영상별 expander 안에 thumbnail·채널·재생 시간·조회수·업로드 시점·링크를 표시했다. 자막 다운로드 spinner까지 연결했지만 GPT 요약·keyword 분석 UI는 미완성이다.

실제 browser 화면이나 실행 output은 날짜 폴더에 보존되지 않았다. 따라서 widget·layout code 작성과 application 실행 성공을 구분한다.

### 2026-07-31 YouTube 앱 확장

전날의 영상 metadata·자막 spinner 뒤에 GPT 초기화, 영상별 요약 expander, Okt keyword 순위와 matplotlib Figure 표시를 연결했다. 검색·자막·model·keyword 단계마다 spinner와 완료 message를 배치했지만 실제 browser screenshot은 없다. `draw_keyword_header()`도 divider만 만들고 header text는 그리지 않는 상태다.

### 2026-08-03~04 LangGraph UI

- 08-03에는 로그인 성공·장바구니 유무 checkbox를 initial LangGraph State로 바꾸고 `invoke()` 결과의 Node log를 표시하도록 작성했다.
- 08-04에는 공항·출장 날짜·조사 옵션을 `TripPlan`으로 만들고 LangGraph State를 `st.session_state`에 보관했다.
- `st.cache_resource`로 model이 포함된 compiled graph를 재사용하고 `graph.stream()`의 현재 Node를 placeholder에 표시하도록 구성했다.
- 두 날짜 모두 실제 browser screenshot과 event output은 없어 UI code 작성과 rendering 성공을 구분한다.

### 2026-08-05 Travel Agent 결과 UI

- `TripPlan`을 pandas DataFrame 표와 요약으로 출력하고 항공·호텔 `selectbox`, 날씨 text, 최종 Markdown 보고서를 한 결과 영역에 연결했다.
- `graph.stream()` event의 현재 Node를 placeholder에 표시하고, 종료 뒤 LangGraph State를 `st.session_state`에 다시 저장하도록 구성했다.
- 최종 코드 폴더의 JSON·agent/weather log는 graph가 조사와 보고서 생성까지 진행한 한 실행의 근거다. 실제 Streamlit browser screenshot은 없어 표·selectbox·Markdown의 rendering 결과는 별도로 확인되지 않았다.
- 항공·호텔 selectbox의 반환값은 Executor 이전 State에 들어가지 않는다. 따라서 화면에서 고른 항목과 최종 보고서가 사용하는 첫 항목은 서로 다를 수 있다. 자세한 data 연결은 [[concepts/llm-agent-state-data-flow|LLM Agent State 기반 단계별 데이터 전달]]에서 다룬다.

UI code와 저장 artifact의 근거 수준은 서로 구분했다. ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/ui/main_view.py] ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/ui/result_view.py] ^[raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json]

## 자주 헷갈리는 점

- Streamlit은 화면을 만드는 framework이지 DuckDuckGo·YouTube·OpenAI 호출 자체를 대신하지 않는다.
- `session_state`에 값을 저장하는 것과 그 값을 다음 model prompt에서 사용하는 것은 다른 작업이다.
- button 아래의 긴 network 작업은 예외·timeout·빈 결과를 각각 처리해야 한다.
- UI에 token metric을 표시하려면 model response metadata가 예상 key를 실제로 제공해야 한다.
- code에 widget이 있어도 실제 browser rendering과 외부 API 성공이 검증된 것은 아니다.
- `st.session_state`는 Streamlit rerun 사이 UI/application data를 보존하고, LangGraph State는 한 graph 실행에서 Node가 공유하는 data다. 같은 dictionary를 넣을 수 있어도 책임은 다르다.
- `st.cache_resource`가 graph 객체를 재사용한다고 매 실행의 State까지 자동으로 안전하게 분리·저장하는 것은 아니다.

## 관련 개념

- [[summaries/2026-07-30-llm-web-search-youtube-pipeline|2026-07-30 웹 검색 RAG와 YouTube 자막 수집]]
- [[summaries/2026-07-31-youtube-caption-summary-keyword-analysis|2026-07-31 YouTube 자막 요약과 키워드 분석]]
- [[concepts/youtube-caption-summary-keyword-pipeline|YouTube 자막 요약과 키워드 분석 파이프라인]]
- [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]]
- [[summaries/2026-08-03-langgraph-stategraph-conditional-routing|2026-08-03 LangGraph StateGraph와 조건부 라우팅]]
- [[summaries/2026-08-04-travel-agent-supervisor-planner|2026-08-04 Travel Agent Supervisor와 Planner]]
- [[summaries/2026-08-05-travel-agent-research-executor-communicator|2026-08-05 Travel Agent Research, Executor와 Communicator]]
- [[concepts/llm-agent-state-data-flow|LLM Agent State 기반 단계별 데이터 전달]]
- [[concepts/langgraph-stategraph-routing|LangGraph StateGraph와 조건부 라우팅]]
- [[entities/langgraph|LangGraph]]
- [[entities/langchain|LangChain]]
- [[entities/python|Python]]
- [[concepts/python-external-data-collection-pipeline|Python 외부 데이터 수집 파이프라인]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.24(금)/2026.07.24(금).md`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/2026.07.25(토).md`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/2026.07.27(월).md`
- `raw/KoreaICT/12. LLM/2026.07.28(화)/2026.07.28(화).md`
- `raw/KoreaICT/12. LLM/2026.07.29(수)/2026.07.29(수).md`
- `raw/KoreaICT/12. LLM/2026.07.30(목)/2026.07.30(목).md`
- `raw/KoreaICT/12. LLM/2026.07.31(금)/2026.07.31(금).md`
- `raw/KoreaICT/12. LLM/2026.08.03(월)/2026.08.03(월).md`
- `raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md`
- `raw/KoreaICT/12. LLM/2026.08.05(수)/2026.08.05(수).md`
- `raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/ui/main_view.py`
- `raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/ui/result_view.py`
- `raw/KoreaICT/12. LLM/교육 자료/최종 코드 파일/travel_agent/data/20260805115437.json`
