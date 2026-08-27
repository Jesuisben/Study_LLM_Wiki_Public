---
title: LangChain
created: 2026-07-31
updated: 2026-08-05
type: entity
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.07.25(토)/2026.07.25(토).md
  - raw/KoreaICT/12. LLM/2026.07.27(월)/2026.07.27(월).md
  - raw/KoreaICT/12. LLM/2026.07.28(화)/2026.07.28(화).md
  - raw/KoreaICT/12. LLM/2026.07.29(수)/2026.07.29(수).md
  - raw/KoreaICT/12. LLM/2026.07.30(목)/2026.07.30(목).md
  - raw/KoreaICT/12. LLM/2026.07.31(금)/2026.07.31(금).md
  - raw/KoreaICT/12. LLM/2026.08.03(월)/2026.08.03(월).md
  - raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md
status: growing
confidence: high
---

# LangChain

## 무엇인가

LangChain은 LLM application에서 model, prompt, message, document loader, text splitter, 검색 tool 같은 구성요소를 연결하는 library 생태계다. 이 위키에서는 2026-07-25에 prompt·model·parser·message history를 연결하는 framework로 처음 직접 등장했고, 07-27~28 vector RAG, 07-29~30 웹 검색·YouTube 수집, 07-31 YouTube 자막 요약 pipeline으로 확장됐다.

## 이 위키에서의 맥락

Python 과목에서는 `requests`, BeautifulSoup, Selenium으로 외부 데이터를 수집했다. LLM 수업은 그 수집 결과를 사람이 분석하는 데서 멈추지 않고, prompt의 context로 바꿔 ChatOpenAI가 답하게 했다. [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]]에서 LangChain은 검색·문서·prompt·model 사이의 접착 계층을 맡는다.

## 핵심 기능 / 특징

### Chat model 연결

`langchain_openai.ChatOpenAI`로 model name, API key, temperature, completion token 한도를 설정한다. API key는 `utility.env_util.get_api_key()`에서 읽도록 작성돼 code와 credential을 분리했다.

### Prompt와 message

`ChatPromptTemplate.from_messages()`로 system message의 `{context}`와 human message를 결합한다. `MessagesPlaceholder(variable_name="messages")`는 호출 시 message 목록을 받을 위치다.

### Runnable chain

수업 code는 `prompt | model` 형태로 prompt 출력이 model 입력으로 이어지는 chain을 만든다. 다만 원본 `create_chain()`의 들여쓰기상 model을 인자로 넘길 때 chain을 반환하지 못할 가능성이 있어, chain을 선언한 것과 실제 호출 성공은 구분해야 한다.

### 검색 tool과 document loader

- `DuckDuckGoSearchResults`, `DuckDuckGoSearchAPIWrapper`: 일반/뉴스 검색과 지역·기간 조건
- `YoutubeLoader`: YouTube URL에서 한국어·영어 자막 document 로드
- `InMemoryChatMessageHistory`: 질문·답변 message 저장

각 구성요소의 객체 생성은 전체 application 성공과 같지 않다. 검색 결과 형식, 자막 제공 여부, model 호출, history 재주입을 각각 확인해야 한다.

## 학습 이력

### 2026-07-25

- `ChatPromptTemplate | ChatOpenAI | OutputParser` LCEL chain과 invoke·batch·stream·structured output을 작성했다.
- 실제 Cafe model response·token·string/JSON output과 multi-turn Streamlit screenshot이 보존됐다.

### 2026-07-27~28

- SQLite→FAISS, PDF→Chroma의 embedding·retriever·context 흐름을 구성했다.
- 07-27은 code-only이고, 07-28은 검색 문서·거리 score·답변·history 화면이 보존됐다.

### 2026-07-29

- DuckDuckGo tool·wrapper와 WebBaseLoader 이론을 배우고 검색·URL 추출 UI를 시작했다.
- crawler와 LLM module이 비어 있어 검색 RAG 전체는 미완성이다.

### 2026-07-30

- DuckDuckGo 결과 → URL → 기사 본문 → context → ChatOpenAI 답변 chain을 작성했다.
- ChatPromptTemplate의 system context와 human question 구조를 사용했다.
- 질문과 답변을 `InMemoryChatMessageHistory`에 저장했다.
- YouTube 검색 결과 URL을 `YoutubeLoader`에 넘겨 자막 document를 읽고 text file로 저장하는 code를 작성했다.
- 실제 model 응답, token metadata, 자막 파일 artifact는 날짜 폴더에 보존되지 않았다.

### 2026-07-31

- `RecursiveCharacterTextSplitter`로 자막 Document를 3,000자 chunk와 300자 overlap으로 나누도록 작성했다.
- `create_stuff_documents_chain`에 영상 분석 prompt와 ChatOpenAI를 연결해 영상별 Markdown 요약을 생성하도록 구성했다.
- `YoutubeLoader`의 Document는 요약 chain의 context와 Okt keyword 분석의 `page_content` 입력으로 각각 사용됐다.
- Python fence 6개는 AST를 통과했지만 실제 caption file·model response·Streamlit 화면은 보존되지 않았다.

### 2026-08-03~04

- 08-03에는 LangChain을 prompt·memory·RAG·Tool을 잇는 순차 pipeline 관점으로 복습하고, 공유 State와 조건부 분기가 필요한 후속 control flow로 [[entities/langgraph|LangGraph]]를 배웠다.
- 08-04 Travel Agent에서 `PromptTemplate | model.with_structured_output(...)` chain을 Supervisor의 `Task` 선택과 Planner의 `TripPlan` 보완에 사용했다.
- LangChain chain이 구조화된 Agent 판단을 만들고 LangGraph가 그 판단을 Node 이동에 사용하도록 역할을 나눴지만, 이날 graph는 Supervisor 다음을 Planner로 고정해 동적 routing까지 연결되지는 않았다.

## 자주 헷갈리는 점

- LangChain이 검색·크롤링·LLM을 자동으로 모두 성공시키는 것은 아니다. 각 integration의 입력과 반환 형식을 application code가 연결해야 한다.
- `MessagesPlaceholder`를 만들었다고 저장된 history가 자동 주입되지는 않는다. invoke input에 실제 message 목록을 넣어야 한다.
- `Document` 객체와 순수 문자열은 다르다. YouTube 자막을 `str(list[Document])`로 저장한 상태는 후속 요약용 정제가 끝난 것이 아니다.
- LangChain을 썼다고 모든 구현이 vector RAG가 되는 것은 아니다. 이날은 embedding·vector store·retriever 없이 검색 API와 crawler를 사용했다.
- 수업의 직선형 LCEL 그림은 순차 조립을 설명하는 비유다. 이를 LangChain 전체가 어떤 조건 처리도 할 수 없다는 뜻으로 확대하지 않는다.
- LangChain의 prompt·model·structured output 책임과 LangGraph의 State·Node·Edge 책임은 함께 사용할 수 있지만 서로 같은 기능은 아니다.

## 관련 개념

- [[summaries/2026-07-30-llm-web-search-youtube-pipeline|2026-07-30 웹 검색 RAG와 YouTube 자막 수집]]
- [[summaries/2026-07-31-youtube-caption-summary-keyword-analysis|2026-07-31 YouTube 자막 요약과 키워드 분석]]
- [[concepts/youtube-caption-summary-keyword-pipeline|YouTube 자막 요약과 키워드 분석 파이프라인]]
- [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]]
- [[concepts/langchain-lcel-output-parser|LangChain LCEL과 Output Parser]]
- [[entities/langgraph|LangGraph]]
- [[concepts/llm-agent-supervisor-routing|LLM Agent Supervisor와 작업 라우팅]]
- [[entities/streamlit|Streamlit]]
- [[concepts/python-external-data-collection-pipeline|Python 외부 데이터 수집 파이프라인]]
- [[entities/python|Python]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.25(토)/2026.07.25(토).md`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/2026.07.27(월).md`
- `raw/KoreaICT/12. LLM/2026.07.28(화)/2026.07.28(화).md`
- `raw/KoreaICT/12. LLM/2026.07.29(수)/2026.07.29(수).md`
- `raw/KoreaICT/12. LLM/2026.07.30(목)/2026.07.30(목).md`
- `raw/KoreaICT/12. LLM/2026.07.31(금)/2026.07.31(금).md`
- `raw/KoreaICT/12. LLM/2026.08.03(월)/2026.08.03(월).md`
- `raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md`
