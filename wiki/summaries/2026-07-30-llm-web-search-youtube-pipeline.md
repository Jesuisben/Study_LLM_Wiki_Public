---
title: 2026-07-30 웹 검색 RAG와 YouTube 자막 수집
created: 2026-07-31
updated: 2026-08-03
type: summary
tags: [python, curriculum, study-log]
sources:
  - raw/KoreaICT/12. LLM/2026.07.30(목)/2026.07.30(목).md
  - raw/KoreaICT/12. LLM/2026.07.31(금)/2026.07.31(금).md
status: growing
confidence: high
---

# 2026-07-30 웹 검색 RAG와 YouTube 자막 수집

## 한 줄 요약

DuckDuckGo 검색 결과의 링크를 따라 기사 본문을 수집하고 그 내용을 LLM prompt의 context로 넣는 Streamlit 앱을 구성한 뒤, YouTube 검색·자막 저장·영상 표시 파이프라인을 시작한 날이다.

전날 [[summaries/2026-07-29-duckduckgo-webbaseloader-search-preparation|07-29]]에 검색·URL 추출·UI만 작성하고 crawler·LLM이 비어 있던 상태를 이어받아, custom crawler와 context·chain을 채운 후 source를 YouTube로 확장했다.

## 전체 교시와 학습 흐름

| 교시 | 학습 내용 | 완료 경계 |
|---|---|---|
| 1교시 | DuckDuckGo 검색 → 링크 추출 → 기사 크롤링 → context 병합 → GPT 답변 | 주요 모듈 코드가 기록됐지만 실행 결과는 보존되지 않음 |
| 2교시 | 앞 실습 이어서 작성 | 별도 코드·결과 없음 |
| 3교시 | `youtube` 패키지 구조와 Streamlit main, 검색·자막·영상 모듈 작성 | 검색·자막 저장·목록 표시는 작성됐고 요약·키워드 분석은 미완성 |
| 4~7교시 | YouTube 패키지 이어서 작성 | 추가 코드·결과 없음 |
| 8교시 | 자습 | 별도 학습 내용 없음 |

수업은 [[concepts/python-external-data-collection-pipeline|Python 외부 데이터 수집 파이프라인]]에서 배운 HTTP 요청·HTML 파싱을, 검색 결과를 근거로 답하는 LLM 애플리케이션으로 확장했다. 같은 날 후반에는 웹 기사 대신 YouTube 자막을 다음 LLM 입력으로 준비하는 구조를 시작했다.

## DuckDuckGo 검색 기반 답변 앱

### 모듈 책임

| 파일 | 책임 |
|---|---|
| `web_search_streamlit.py` | 화면 입력과 검색·크롤링·LLM 호출의 전체 순서 조정 |
| `search_util.py` | DuckDuckGo 일반/뉴스 검색과 결과 문자열의 링크 추출 |
| `crawler_util.py` | URL 요청, BeautifulSoup 본문 추출, 여러 기사 병합 |
| `llm_util.py` | ChatOpenAI model과 prompt/chain 생성 |
| `ui_util.py` | sidebar, 입력창, 검색 결과, 기사, 답변, token 사용량 표시 |

### 입력 → 처리 → 결과

1. 사용자가 질문, 지역, 뉴스 전용 여부, 최대 completion token을 고른다.
2. DuckDuckGo에서 일반 또는 최근 일주일 뉴스 결과를 문자열로 받는다.
3. 결과를 빈 줄 두 개 단위로 나누고 `link:` 뒤 URL을 추출한다.
4. 각 URL을 `requests.get()`으로 요청하고 `article` → `div#CmAdContent` → `body` 순서로 본문을 찾는다.
5. 기사 문자열을 합쳐 최대 12,000자까지만 prompt의 `context`에 넣는다.
6. 질문을 human message로 전달하고 ChatOpenAI 답변과 token 사용량을 Streamlit에 표시한다.
7. 질문과 답변을 `InMemoryChatMessageHistory`에 추가한다.

이 구조의 핵심은 [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]]이다. 검색 결과 자체가 아니라 실제 기사 본문을 LLM의 근거 문맥으로 사용한다.

### 코드상 주의점

- `create_chain(model)` 호출은 model이 `None`이 아닌데, 원본의 `create_chain()`은 prompt 생성과 `return chain`을 `if model is None:` 안에만 둔다. 따라서 기록된 코드 그대로라면 `chain`이 `None`이 되어 `chain.invoke(...)`에서 실패할 가능성이 높다.
- `InMemoryChatMessageHistory`에는 메시지를 저장하지만 prompt의 `MessagesPlaceholder`에 넘기는 값은 현재 질문 한 건뿐이다. 저장된 history가 다음 호출의 입력에 다시 연결되지는 않는다.
- `context[:12000]`은 문자 수 기준 단순 절단이다. token 한도, 기사별 중요도, 문서 경계는 반영하지 않는다.
- URL 추출은 DuckDuckGo 도구의 문자열 출력에 `link:`가 있다는 형식에 의존한다. 반환 형식이 바뀌면 깨질 수 있다.
- crawler가 URL별 오류 문자열도 article 목록에 넣을 수 있어, 오류 문구가 context에 섞일 수 있다.
- `article`, 특정 `div`, 마지막 `body` 순서의 fallback은 여러 사이트를 다루기 위한 시도지만, 광고·메뉴 등 본문 외 text가 포함될 수 있다.

## YouTube 검색·자막 수집 앱

### 준비한 패키지

`youtube` 패키지에는 `youtube_streamlit.py`, `youtube_util.py`, `video_util.py`와 당일에는 비어 있던 `keyword_util.py`, `llm_util.py`, `ui_util.py`, `stopword.txt`가 기록됐다. Markdown 표시용 text도 별도 파일로 계획했다. 이 빈 모듈은 [[summaries/2026-07-31-youtube-caption-summary-keyword-analysis|다음 날]] 자막 chunk·LLM 요약·Okt 키워드 분석·graph 표시 code로 채워진다.

### 작성된 흐름

1. sidebar에서 생성형 AI, ChatGPT, Python, LangChain, Streamlit, RAG, LangGraph 중 검색어와 결과 개수를 고른다.
2. `YoutubeSearch(...).to_dict()`로 영상 metadata를 가져온다.
3. 상대 URL에 YouTube prefix를 붙이고 `content`, `summary` 필드를 초기화한다.
4. Streamlit expander에서 thumbnail·채널·재생 시간·조회수·업로드 시점·링크를 표시한다.
5. `YoutubeLoader`로 한국어·영어 자막을 불러온다.
6. 제목에서 파일명 금지 문자를 제거하고 `captions/` 아래 text로 저장한다.

### 미완성 경계

- main의 GPT 준비·요약·키워드 분석·지원 구간은 비어 있고 마지막에 `pass`가 있다.
- `keyword_util.py`, YouTube용 `llm_util.py`, `ui_util.py`, `stopword.txt`의 본문도 비어 있다.
- 검색 결과·자막 다운로드·파일 생성·Streamlit 화면의 실제 실행 결과나 저장 artifact는 날짜 폴더에 없다.
- 자막은 `Document` 목록을 `str(...)`로 저장한다. 후속 요약에 쓸 순수 text 정제 방식은 아직 작성되지 않았다.
- 따라서 이날 확인 가능한 것은 검색·자막 수집 code와 UI 골격이며, “YouTube GPT Summary” 전체 기능의 완성이나 실행 성공은 아니다.

## 왜 이 순서로 배웠는가

오전 실습은 외부 정보를 `검색 → 수집 → context → LLM`으로 바꾸는 전체 흐름을 한 번 연결한다. 오후 실습은 같은 구조에서 source를 뉴스 기사에서 YouTube 자막으로 바꾼다. 즉 검색 대상은 달라도 **외부 source를 수집하고 정제해 LLM이 읽을 context로 만든다**는 공통 설계를 반복한 것이다.

[[entities/langchain|LangChain]]은 검색 도구·document loader·prompt·model chain을 연결하고, [[entities/streamlit|Streamlit]]은 입력·진행 상태·중간 결과·답변을 한 화면에서 확인하게 한다.

## 헷갈리기 쉬운 점

- 이 실습은 검색 결과를 prompt에 넣는 검색 증강 패턴이지만 embedding, vector store, similarity retriever는 사용하지 않는다. 전형적인 vector RAG와 같은 구현으로 보면 안 된다.
- 검색 성공, URL 추출 성공, 기사 본문 수집 성공, LLM 응답 성공은 각각 다른 완료 상태다.
- `history` 객체에 저장하는 것과 그 history를 다음 prompt에 실제로 전달하는 것은 다르다.
- YouTube 검색 metadata와 영상 자막은 다른 데이터다. 검색 결과가 있다고 자막도 반드시 있는 것은 아니다.
- Streamlit 화면 code가 있다는 사실은 외부 API·network·model 호출이 실행됐다는 증거가 아니다.

## 이전·다음 연결

- Python 선행: [[concepts/python-external-data-collection-pipeline|Python 외부 데이터 수집 파이프라인]], [[comparisons/beautifulsoup-vs-selenium|BeautifulSoup vs Selenium]], [[entities/python|Python]]
- 당일 핵심: [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]], [[entities/langchain|LangChain]], [[entities/streamlit|Streamlit]]
- 후속: [[summaries/2026-07-31-youtube-caption-summary-keyword-analysis|2026-07-31]]에는 YouTube 자막 chunk·LLM 요약 chain·keyword 분석·Streamlit 결과 표시 code가 추가된다. 자세한 단계는 [[concepts/youtube-caption-summary-keyword-pipeline|YouTube 자막 요약과 키워드 분석 파이프라인]]에서 이어진다. 저장된 웹 검색 대화 history의 prompt 재주입은 별도 미완성 경계로 남는다.

## 출처

- `raw/KoreaICT/12. LLM/2026.07.30(목)/2026.07.30(목).md`
- `raw/KoreaICT/12. LLM/2026.07.31(금)/2026.07.31(금).md` — 다음 날 완성된 후속 단계 확인
- 대상 날짜 폴더에는 별도 첨부파일이 없다.
