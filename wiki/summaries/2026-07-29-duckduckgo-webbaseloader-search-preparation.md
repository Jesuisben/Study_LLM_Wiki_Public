---
title: 2026-07-29 DuckDuckGo·WebBaseLoader 검색 파이프라인 준비
created: 2026-07-31
updated: 2026-07-31
type: summary
tags: [python, curriculum, study-log]
sources:
  - raw/KoreaICT/12. LLM/2026.07.29(수)/2026.07.29(수).md
  - raw/KoreaICT/12. LLM/2026.07.29(수)/첨부파일/Pasted image 20260729144143.png
status: growing
confidence: high
---

# 2026-07-29 DuckDuckGo·WebBaseLoader 검색 파이프라인 준비

## 한 줄 요약

오전 취업준비 설명회 뒤 DuckDuckGo 검색 결과의 title·snippet·URL과 실제 본문 Document를 구분하고, 검색·URL 추출·Streamlit UI 모듈을 작성했지만 crawler·LLM·history·최종 답변은 비어 있어 웹 검색 RAG의 전반부만 준비한 날이다.

## 이전 날짜에서 이어받은 것

[[summaries/2026-07-28-pdf-chroma-rag-chat-history|07-28]]은 local PDF를 Chroma에 저장해 검색했다. 이날은 저장된 내부 문서 대신 web search로 URL을 찾고 full article text를 가져오는 [[concepts/search-crawl-context-llm-pipeline|검색·크롤링 context pipeline]]으로 source 경계를 옮겼다. 오전 1~4교시의 취업준비 설명회는 별도 [[summaries/2026-07-29-developer-job-preparation-strategy|취업 준비 Summary]]가 책임진다.

## 전체 수업 순서

| 구간 | 입력 → 처리 → 결과 | 근거 수준 |
|---|---|---|
| 1~4교시 | 취업준비 전략설명회 | LLM 실습 내용 없음, 별도 과목 Summary 참조 |
| 5교시 이론 | query → DuckDuckGo title·snippet·URL → WebBaseLoader full text | 교육 설명·도식 |
| 5교시 code | Streamlit option/question → 검색 → URL 추출 → 기사 수집 호출 | UI·search code 작성 |
| 5~8교시 후반 | context·LLM·history·답변 예정 | main은 `pass`, crawler는 `pass`, LLM file은 빈 fence |

## 검색 tool과 wrapper의 책임

`DuckDuckGoSearchAPIWrapper`는 region·time 조건을 가진 실제 검색 engine wrapper로 설명된다. `DuckDuckGoSearchResults`는 wrapper를 LangChain tool 형태로 사용하고 여러 결과를 하나의 string으로 합친다. 원본은 결과 field를 snippet·title·link로 설명한다.

`search_util.py`는 일반 검색과 최근 일주일 news 검색을 분리하고, 결과 사이에 빈 줄 두 개를 둔다. `extract_links`는 각 조각의 `link:` 뒤 문자열을 URL로 취한다. 이는 library string 형식에 의존하며 structured list/dictionary parsing이 아니다.

## WebBaseLoader가 필요한 이유

첨부 도식은 search tool이 보통 article title·snippet·URL만 주고, RAG에는 full article text가 필요하므로 URL 목록을 WebBaseLoader에 넘겨 Document를 만든 뒤 embedding/vector DB로 이어지는 흐름을 보여 준다. 이는 교육 diagram이지 실제 URL load·Document·embedding 결과가 아니다.

원본은 WebBaseLoader의 `load`, `aload`, `lazy_load`, `alazy_load`와 BeautifulSoup text option을 설명하지만 이날 code에는 WebBaseLoader를 실제 호출하는 부분이 없다. 대신 다음 날 완성되는 custom `requests`+BeautifulSoup crawler의 골격을 시작한다.

## 작성된 모듈의 입력·처리·결과

| 파일 | 작성된 책임 | 남은 책임 |
|---|---|---|
| `web_search_streamlit.py` | page/state, option, question, search/news 분기, URL 추출, crawler 호출, 중간 UI | context, LLM, history, answer; main 끝 `pass` |
| `ui_util.py` | sidebar·질문·spinner·검색 결과·link·article·answer·token UI 함수 | 실제 runtime 결과 없음 |
| `search_util.py` | DuckDuckGo engine 생성·invoke·URL string parsing | 반환 형식 변화·중복·URL 검증 처리 없음 |
| `crawler_util.py` | imports와 `get_articles` 이름 | 본문이 `pass` |
| `llm_util.py` | 없음 | model·prompt·chain 전체 |

## code·절차·실행 결과 경계

- `ddgs`, YouTube 관련 package 이름·version은 설치 지시이며 설치 완료 output이 아니다.
- 검색 engine과 `invoke` code는 있지만 실제 DuckDuckGo 결과·URL 목록·HTTP status·article text는 보존되지 않았다.
- `get_articles`는 호출되지만 함수 본문이 `pass`여서 실제 기사 list를 만들지 못한다.
- main의 context·LLM·history·결과 구간은 주석만 있고 `pass`다.
- broad exception도 `pass`이므로 오류가 화면이나 log에 드러나지 않을 수 있다.
- Streamlit UI 함수가 있어도 browser screenshot은 없다.
- source 표의 `kr-ko`와 설명 중 일부 다른 region 표기가 함께 있으므로 실제 실행 인자 `kr-ko`를 우선한다.

## 다음 날짜로 이어진 것

[[summaries/2026-07-30-llm-web-search-youtube-pipeline|07-30]]에는 custom crawler의 article/body fallback, context 결합, ChatOpenAI chain, token UI가 추가된다. 같은 날 후반에는 검색 source를 YouTube metadata·자막으로 바꾸지만 요약·keyword 분석과 물리 caption artifact는 남지 않는다.

## 관련 페이지

- [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]]
- [[concepts/vector-rag-embedding-retrieval|Vector RAG의 embedding·vector store·retrieval]]
- [[entities/langchain|LangChain]]
- [[entities/streamlit|Streamlit]]
- [[concepts/python-external-data-collection-pipeline|Python 외부 데이터 수집 파이프라인]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.29(수)/2026.07.29(수).md`
- `raw/KoreaICT/12. LLM/2026.07.29(수)/첨부파일/Pasted image 20260729144143.png`
