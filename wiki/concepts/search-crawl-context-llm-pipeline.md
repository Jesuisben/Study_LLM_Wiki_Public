---
title: 검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인
created: 2026-07-31
updated: 2026-07-31
type: concept
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.07.29(수)/2026.07.29(수).md
  - raw/KoreaICT/12. LLM/2026.07.30(목)/2026.07.30(목).md
status: growing
confidence: high
---

# 검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인

## 정의

사용자 질문으로 웹을 검색하고, 검색된 문서의 본문을 수집해 LLM prompt의 context로 전달하는 처리 흐름이다. 2026-07-30 수업에서는 DuckDuckGo 결과의 URL을 추출하고 BeautifulSoup으로 기사 text를 모은 뒤 ChatOpenAI에 질문과 함께 넣었다.

검색으로 외부 근거를 가져와 생성 답변을 보강한다는 점에서 Retrieval-Augmented Generation(RAG)의 한 형태다. 다만 이날 구현에는 embedding, vector database, chunk similarity 검색이 없으므로 **검색 API와 크롤링을 직접 연결한 단순 검색 증강 방식**으로 구분하는 편이 정확하다.

## 왜 중요한가

LLM 내부 지식만으로 답하면 최신 정보나 특정 문서의 근거가 부족할 수 있다. 외부 source를 먼저 찾고 context로 주면 답변이 어떤 자료에 기반하는지 통제하기 쉬워진다. 동시에 검색·수집·정제·prompt·model 중 어느 단계에서 문제가 생겼는지 나누어 진단할 수 있다.

## 핵심 설명

### 2026-07-29 준비 상태

[[summaries/2026-07-29-duckduckgo-webbaseloader-search-preparation|07-29]]에는 DuckDuckGo wrapper/tool, title·snippet·URL과 full article의 차이, WebBaseLoader 흐름을 배우고 검색·URL 추출·UI code를 작성했다. 그러나 crawler는 `pass`, LLM module은 비어 있고 main의 context·answer 구간도 `pass`여서 검색 결과·article·답변 성공은 없다.

### 1. 질문과 검색 조건

Streamlit 화면에서 질문, 지역, 뉴스 전용 여부, 최대 completion token을 받는다. 질문은 검색 query이면서 마지막 LLM human message이기도 하다.

### 2. 검색과 URL 추출

DuckDuckGo 일반 검색 또는 최근 일주일 뉴스 검색을 실행한다. 결과 문자열을 문서 구분자로 나눈 뒤 각 조각에서 `link:` 뒤 URL을 추출한다. 이 방식은 간단하지만 tool의 문자열 표현 형식에 결합돼 있다.

### 3. 본문 수집

각 URL에 HTTP 요청을 보내고 BeautifulSoup으로 다음 후보를 차례로 찾는다.

1. `article` 요소
2. `div#CmAdContent`
3. `body` 전체

앞 후보가 없을 때 뒤 후보로 넘어가는 fallback이다. 여러 사이트를 처리할 가능성은 높이지만, 마지막 `body`는 메뉴·광고·footer까지 섞을 수 있다.

### 4. context 구성

수집한 article text를 빈 줄 두 개로 합치고 앞 12,000자만 사용한다. 이는 prompt가 지나치게 길어지는 것을 막는 최소한의 제한이지만 token 수, 문서별 비중, 의미 단위 chunk를 고려한 선택은 아니다.

### 5. prompt와 model chain

[[entities/langchain|LangChain]]의 `ChatPromptTemplate`에 system instruction, `{context}`, human question을 배치하고 ChatOpenAI model과 pipe 연산자로 연결한다. model은 `gpt-4o-mini`, 낮은 temperature, 화면에서 정한 completion token 한도를 사용하도록 기록됐다.

### 6. 화면과 history

[[entities/streamlit|Streamlit]]은 검색 결과·링크·기사·답변·token 사용량을 단계별로 보여 준다. `InMemoryChatMessageHistory`에 질문과 답을 저장하지만, 저장된 과거 메시지를 다음 prompt의 `messages`에 다시 넣는 연결은 기록된 main code에 없다.

## 단계별 완료 조건

| 단계 | 확인할 것 | 다음 단계 성공으로 확대하면 안 되는 경우 |
|---|---|---|
| 검색 | 결과와 URL 형식 | 검색 문자열만 있고 유효 URL이 없음 |
| 크롤링 | status, 본문 후보, 실제 text | HTTP 요청 code만 존재 |
| 정제 | 오류·메뉴 제거, 문서 경계 | article 목록에 오류 문자열이 섞임 |
| context | 길이와 source 범위 | 단순 문자 절단만 수행 |
| chain | prompt·model·parser 연결 | chain 생성 code만 있고 반환 경로가 잘못됨 |
| 응답 | model response와 metadata | UI 함수만 작성됨 |
| 대화 | 저장과 다음 prompt 재주입 | history에 append만 하고 읽지 않음 |

## 수업 코드에서 확인한 위험

- `create_chain(model)`에 model을 넘기면 원본 함수의 `if model is None:` 블록을 건너뛰어 반환값이 `None`이 될 수 있다.
- crawler의 broad exception은 실패 원인을 문자열로 바꿔 반환한다. 이 문자열이 제거되지 않으면 LLM context에 포함될 수 있다.
- 검색 결과 문자열 parsing은 library 출력 형식 변경에 취약하다.
- 문자 수 12,000 제한은 model tokenizer의 실제 token 수와 같지 않다.
- source URL이나 기사별 구분을 답변과 함께 명시적으로 보존하지 않아 citation 추적이 어렵다.

## 자주 헷갈리는 점

- **검색 결과 snippet과 기사 본문은 다르다.** 이날은 URL을 따라 본문을 다시 수집했다.
- **크롤링과 retrieval은 같은 말이 아니다.** 크롤링은 문서를 가져오고, retrieval은 질문에 필요한 문서를 선택한다.
- **history 저장과 multi-turn 대화는 다르다.** 다음 호출에 과거 메시지를 넣어야 대화 문맥으로 사용된다.
- **context가 길수록 항상 좋은 것은 아니다.** 잡음·중복·서로 충돌하는 기사가 늘 수 있다.
- **외부 source가 있어도 답변이 자동으로 사실이 되지는 않는다.** source 품질, 최신성, prompt, model 해석을 별도로 검증해야 한다.

## 관련 개념

- [[summaries/2026-07-30-llm-web-search-youtube-pipeline|2026-07-30 웹 검색 RAG와 YouTube 자막 수집]]
- [[concepts/python-external-data-collection-pipeline|Python 외부 데이터 수집 파이프라인]]
- [[comparisons/beautifulsoup-vs-selenium|BeautifulSoup vs Selenium]]
- [[entities/langchain|LangChain]]
- [[entities/streamlit|Streamlit]]
- [[entities/python|Python]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.29(수)/2026.07.29(수).md`
- `raw/KoreaICT/12. LLM/2026.07.30(목)/2026.07.30(목).md`
