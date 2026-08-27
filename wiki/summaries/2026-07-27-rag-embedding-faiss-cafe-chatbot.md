---
title: 2026-07-27 RAG·Embedding·FAISS 카페 챗봇
created: 2026-07-31
updated: 2026-07-31
type: summary
tags: [python, curriculum, study-log]
sources:
  - raw/KoreaICT/12. LLM/2026.07.27(월)/2026.07.27(월).md
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727093946.png
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727094844.png
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727095104.png
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727095324.png
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727095623.png
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727095629.png
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727095716.png
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727095958.png
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727100027.png
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727100702.png
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727101133.png
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727161203.png
status: growing
confidence: high
---

# 2026-07-27 RAG·Embedding·FAISS 카페 챗봇

## 한 줄 요약

외부 문서를 질문 전에 검색해 prompt를 보강하는 RAG를 embedding·vector store·retriever·chunk 관점에서 배우고, SQLite의 카페 문서를 OpenAI embedding과 FAISS에 저장·검색해 GPT 답변으로 연결하는 Streamlit code를 작성한 날이다.

## 이전 날짜에서 이어받은 것

[[summaries/2026-07-25-langchain-lcel-structured-output-chat-memory|07-25]]의 prompt→model→parser chain 앞에 retrieval 단계를 추가했다. [[concepts/langchain-lcel-output-parser|LCEL]]은 생성 계층을 연결하고, 이날 새로 배운 [[concepts/vector-rag-embedding-retrieval|vector RAG]]는 어떤 외부 문서를 context로 고를지 맡는다.

## 전체 수업 순서

| 구간 | 입력 → 처리 → 결과 | 근거 수준 |
|---|---|---|
| 1교시 전반 | RAG 이론 → retrieval·augmentation·generation 구분 | 교육 도식·설명 |
| 1교시 후반 | 문장 → embedding vector → cosine/거리 기반 의미 검색 | 교육 도식·수치 예시 |
| 1교시 말미 | 큰 문서 → chunk·overlap → retriever | 교육 도식·설명 |
| 2~6교시 | cafe text → SQLite → embedding → FAISS 저장/load → top-k 검색 → context → GPT | Python/Streamlit code 작성, 실제 저장 폴더·화면·stdout 없음 |
| 7~8교시 | 자습 | 결과 없음 |

## RAG의 입력·처리·결과

RAG는 질문과 관련된 문서를 먼저 찾고(Retrieval), 찾은 내용을 prompt에 넣고(Augmented), model이 그 context로 답하게 한다(Generation). 이날 수업은 keyword 검색보다 embedding 기반 의미 검색을 중심으로 설명했다. 이는 다음 날 PDF와 Chroma, 07-29~30 웹 검색·크롤링 방식의 기준선이 된다.

Embedding은 text를 vector로 바꾸고, vector store는 문서 vector와 metadata를 저장한다. retriever는 질문 vector와 가까운 문서를 top-k로 선택한다. cosine similarity 도식과 빵의 sweet/savory 공간은 의미 검색을 설명하는 교육 예시이며 실제 model 차원·임계값 실험 결과가 아니다.

## chunk와 overlap

큰 document를 작은 의미 단위로 나누면 관련 구간만 검색할 수 있다. overlap은 문장 경계가 chunk 사이에서 잘리는 것을 줄이기 위해 앞 chunk 일부를 다음 chunk에 반복한다. 이날은 개념 그림이 있고 실제 Cafe SQLite 문서에는 별도 splitter를 적용하지 않는다. 따라서 chunk 효과를 측정한 실험으로 확대하지 않는다.

## Cafe RAG 네 파일의 책임

| 파일 | 책임 | 확인 상태 |
|---|---|---|
| `rag_example_01_new.py` | 카페 문서 5개를 SQLite `documents`에 저장 | code 작성, DB artifact 없음 |
| `rag_example_02_new.py` | SQLite 행을 문자열 list로 읽고 출력 | code 작성, 출력 없음 |
| `rag_example_03_new.py` | 업로드 DB → 문서 → OpenAI embedding → FAISS local 저장 | Streamlit code 작성, 저장 결과 없음 |
| `rag_example_04_new.py` | FAISS load → retriever top-k → cosine 계산 → context → ChatOpenAI 답변 | Streamlit code 작성, 화면·답변 없음 |

## 파일과 데이터 흐름

첫 파일은 `data/cafe.db`와 `documents` table을 만들고 다섯 메뉴 설명을 넣도록 작성됐다. 둘째는 이를 순서대로 읽는다. 셋째는 사용자가 업로드한 SQLite 파일을 `temp/`에 저장하고 문서를 읽은 뒤 `FAISS.from_texts`와 `save_local("vector_db")`를 호출한다. 성공 UI는 `index.faiss`와 `index.pkl`을 예상 구조로 표시한다.

넷째는 local FAISS를 load하고 question을 retriever에 전달한다. 검색 문서와 query/document embedding의 cosine 값을 화면에 보인 뒤 문서 text를 context로 합쳐 `prompt | model | parser` chain에 넣는다.

## 코드·설정·artifact·실행 결과 경계

- package 이름·version은 설치 지시이며 설치 성공 output은 없다.
- SQLite 생성·insert code는 있으나 `cafe.db`는 대상 날짜 폴더에 없다.
- OpenAIEmbeddings 객체·FAISS 생성·save call은 있으나 `vector_db/index.faiss`, `index.pkl` 물리 파일이 없다.
- retriever·cosine·ChatOpenAI code는 있으나 검색 문서, score, GPT 답변, token, Streamlit 화면이 없다.
- `allow_dangerous_deserialization=True`는 local pickle 계열 artifact를 신뢰하고 load하는 선택이므로 출처가 불명확한 파일에 일반화하지 않는다.
- custom cosine은 검색된 문서를 다시 embedding해 표시용 점수를 계산한다. FAISS가 내부적으로 사용한 검색 metric과 동일한 score라고 단정하지 않는다.
- API key 조회와 embedding/model client 생성 code는 network 호출 성공·비용 측정을 증명하지 않는다.

## 첨부 artifact 판정

12개 PNG는 RAG 단계, 활용 분야, scalar/vector, embedding, cosine, 의미 공간, chunk·overlap, retriever, 전체 Cafe RAG 흐름, context 역할을 설명하는 교육 도식이다. 16:12의 `Understanding Context in RAG`도 실제 카페 메뉴를 가져오면 추측 대신 근거 답변을 만들 수 있다는 설명 그림이며, application 실행 screenshot이 아니다.

## 다음 날짜로 이어진 것

[[summaries/2026-07-28-pdf-chroma-rag-chat-history|07-28]]에는 SQLite의 짧은 문서 대신 PDF를 읽고 chunk로 나누며, FAISS 대신 persisted Chroma를 사용한다. [[summaries/2026-07-29-duckduckgo-webbaseloader-search-preparation|07-29]]에는 저장된 내부 문서가 아니라 검색 엔진과 WebBaseLoader로 외부 웹 문서를 가져오는 방향으로 확장한다.

## 관련 페이지

- [[concepts/vector-rag-embedding-retrieval|Vector RAG의 embedding·vector store·retrieval]]
- [[entities/langchain|LangChain]]
- [[entities/streamlit|Streamlit]]
- [[concepts/langchain-lcel-output-parser|LangChain LCEL과 Output Parser]]
- [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.27(월)/2026.07.27(월).md`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727093946.png`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727094844.png`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727095104.png`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727095324.png`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727095623.png`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727095629.png`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727095716.png`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727095958.png`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727100027.png`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727100702.png`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727101133.png`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727161203.png`
