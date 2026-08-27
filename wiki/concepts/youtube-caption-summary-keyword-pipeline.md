---
title: YouTube 자막 요약과 키워드 분석 파이프라인
created: 2026-08-03
updated: 2026-08-03
type: concept
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.07.30(목)/2026.07.30(목).md
  - raw/KoreaICT/12. LLM/2026.07.31(금)/2026.07.31(금).md
status: growing
confidence: high
---

# YouTube 자막 요약과 키워드 분석 파이프라인

## 정의

YouTube 검색 결과에서 영상 metadata와 자막을 가져와 LangChain Document로 처리하고, LLM 영상 요약과 형태소 기반 키워드 빈도 분석을 만든 뒤 Streamlit 화면에 표시하는 처리 흐름이다.

이 Vault에서는 [[summaries/2026-07-30-llm-web-search-youtube-pipeline|2026-07-30]]에 검색·자막 저장·영상 카드 골격으로 시작했고, [[summaries/2026-07-31-youtube-caption-summary-keyword-analysis|2026-07-31]]에 chunk·LLM 요약·Okt 명사 빈도·graph 표시 code가 추가됐다.

## 왜 중요한가

이 파이프라인은 “영상 URL을 찾았다”와 “영상 내용을 분석했다” 사이에 여러 독립 단계를 보여 준다. 검색, 자막 제공 여부, Document 로드, chunk 분할, model 호출, token filtering, graph rendering 중 하나만 실패해도 최종 결과가 달라진다. 단일 성공 여부보다 단계별 입력·출력과 증거를 나누어 보는 것이 중요하다.

## 핵심 설명

### 1. 검색과 metadata 정규화

`YoutubeSearch(keyword, max_results).to_dict()`로 영상 목록을 받고 상대 URL에 YouTube prefix를 붙인다. title·channel·duration·views·publish time·thumbnail은 검색 metadata이며 자막 본문과는 다르다.

### 2. 자막을 Document로 로드

`YoutubeLoader.from_youtube_url()`은 한국어·영어 자막을 LangChain `Document` 목록으로 읽도록 작성됐다. 자막이 없거나 loader가 실패하면 빈 목록을 반환해 해당 영상의 요약을 건너뛴다.

검색 결과 존재, 자막 존재, loader 성공은 각각 별도 완료 상태다.

### 3. 저장과 분석용 표현을 구분

자막 저장 code는 `str(list[Document])`를 text file에 쓴다. 반면 요약과 keyword 분석은 memory의 Document 객체와 `page_content`를 사용한다.

- 저장 형식: Document 표현과 metadata가 섞인 문자열
- 요약 입력: chunk로 나눈 Document 목록
- 빈도 입력: 여러 Document의 `page_content`를 합친 문자열

같은 자막을 사용하지만 목적에 따라 표현이 다르다.

### 4. chunk와 LLM 요약

`RecursiveCharacterTextSplitter`가 Document를 3,000자 단위, 300자 overlap으로 분할한다. `create_stuff_documents_chain()`은 chunk를 한 context로 구성해 ChatOpenAI에 전달하고 다음 항목을 Markdown으로 요청한다.

- 핵심 주제
- 긍정/부정 분위기
- 주요 키워드
- 자주 언급된 인물
- 핵심 쟁점

이는 [[entities/langchain|LangChain]]의 loader→splitter→prompt→model chain 사용 사례다. code에 chain이 있다는 사실은 실제 OpenAI response가 보존됐다는 뜻이 아니다.

### 5. 형태소 기반 키워드 빈도

모든 영상 자막의 `page_content`를 합친 뒤 [[entities/konlpy|KoNLPy]] Okt `nouns()`로 명사를 추출한다. 길이 2자 이상이고 `stopword.txt`에 없는 단어만 남겨 `Counter.most_common(top_n)`으로 순위를 만든다.

이 단계는 [[concepts/korean-text-mining-pipeline|한국어 텍스트 마이닝 파이프라인]]을 LLM 수업의 YouTube 자막에 재사용한 것이다. LLM이 생성한 요약문의 “주요 키워드”와 실제 자막 token count는 계산 방식과 의미가 다르다.

### 6. 화면 표시

[[entities/streamlit|Streamlit]]은 다음 결과를 단계별로 표시하도록 작성됐다.

1. 검색 조건과 spinner
2. 영상 metadata와 원본 링크
3. 영상별 LLM 요약 expander
4. 상위 키워드 순위
5. [[entities/matplotlib|matplotlib]] 막대그래프

## 단계별 완료 조건

| 단계 | 필요한 확인 | 다음 단계 성공으로 확대하면 안 되는 경우 |
|---|---|---|
| 검색 | 결과 수·URL·metadata | 검색 code만 존재 |
| 자막 | 영상별 Document·언어·빈 결과 | 영상 metadata만 존재 |
| 저장 | 실제 caption file과 내용 | `write()` 호출만 존재 |
| chunk | 개수·길이·문서 경계 | splitter 설정만 존재 |
| 요약 | model response·오류·사용량 | prompt·chain code만 존재 |
| keyword | token·stopword·빈도 결과 | Okt·Counter 호출만 존재 |
| 시각화 | Streamlit 화면 또는 저장 image | Figure 생성 code만 존재 |

2026-07-31 원본에는 source code만 있고 caption·response·keyword·화면·graph artifact가 없다. 그러므로 현재 근거 수준은 **pipeline code 작성**이다.

## 수업 코드에서 확인한 위험

- model utility가 API key 인자를 `print()`한다. 실제 secret이 전달되면 terminal/log에 노출될 수 있다.
- `YoutubeLoader`의 broad exception은 오류를 출력하고 빈 목록으로 바꾼다. 최종 화면에서 “자막 없음”과 network·package 오류가 같은 상태처럼 보일 수 있다.
- 모든 영상 자막을 합쳐 keyword를 계산하므로 영상별 빈도·길이 차이가 사라진다.
- 자막 저장 시 순수 text가 아니라 Document 목록의 문자열 표현을 쓰므로 재사용 형식이 불안정할 수 있다.
- chunk는 문자 수 기준이며 model tokenizer의 실제 token 수와 같지 않다.
- 여러 외부 호출을 한 번에 수행하므로 timeout·rate limit·부분 성공을 별도로 기록해야 한다.

## 자주 헷갈리는 점

- **YouTube 검색과 자막 retrieval은 다르다.** 검색 결과에 자막이 없을 수 있다.
- **LLM 요약과 빈도 분석은 다르다.** 전자는 생성 model, 후자는 실제 자막 token count다.
- **chunk overlap은 중복 문맥을 보존하지만 빈도 분석에는 적용되지 않는다.** keyword 함수는 원본 `page_content`를 직접 합친다.
- **코드 문법 통과와 실행 성공은 다르다.** package import, network, credential, model, browser rendering이 남아 있다.
- **이 구현은 vector RAG가 아니다.** embedding·vector store·similarity retriever 없이 YouTube 자막을 직접 context로 전달한다.

## 관련 개념

- [[summaries/2026-07-30-llm-web-search-youtube-pipeline|2026-07-30 웹 검색 RAG와 YouTube 자막 수집]]
- [[summaries/2026-07-31-youtube-caption-summary-keyword-analysis|2026-07-31 YouTube 자막 요약과 키워드 분석]]
- [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]]
- [[concepts/korean-text-mining-pipeline|한국어 텍스트 마이닝 파이프라인]]
- [[entities/langchain|LangChain]]
- [[entities/streamlit|Streamlit]]
- [[entities/konlpy|KoNLPy]]
- [[entities/matplotlib|matplotlib]]
- [[entities/openai-api|OpenAI API]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.30(목)/2026.07.30(목).md`
- `raw/KoreaICT/12. LLM/2026.07.31(금)/2026.07.31(금).md`
