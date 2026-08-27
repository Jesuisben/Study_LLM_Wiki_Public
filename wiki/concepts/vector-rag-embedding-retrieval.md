---
title: Vector RAG의 embedding·vector store·retrieval
created: 2026-07-31
updated: 2026-07-31
type: concept
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.07.27(월)/2026.07.27(월).md
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727093946.png
  - raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727101133.png
  - raw/KoreaICT/12. LLM/2026.07.28(화)/2026.07.28(화).md
  - raw/KoreaICT/12. LLM/2026.07.28(화)/첨부파일/Pasted image 20260728094006.png
  - raw/KoreaICT/12. LLM/2026.07.28(화)/첨부파일/Pasted image 20260728094021.png
status: growing
confidence: high
---

# Vector RAG의 embedding·vector store·retrieval

## 정의

Vector RAG는 외부 document를 embedding vector로 저장하고, 질문 vector와 가까운 document를 retrieval해 prompt context로 넣은 뒤 LLM 답변을 생성하는 구조다. 2026-07-27에는 SQLite→FAISS, 07-28에는 PDF→chunk→Chroma 두 흐름으로 반복됐다.

## 왜 중요한가

keyword가 정확히 일치하지 않아도 의미가 비슷한 문서를 찾을 수 있고, model을 다시 학습하지 않고도 외부 자료를 답변 근거로 제공할 수 있다. 그러나 retrieval된 문서의 존재는 답변의 완전한 사실성·최신성·citation을 자동 보장하지 않는다.

## 전체 입력 → 처리 → 결과

1. source를 읽는다: SQLite row, PDF page 같은 text를 얻는다.
2. 필요하면 chunk로 나눈다: 07-28 PDF는 300자·overlap 50을 사용한다.
3. embedding model이 각 text를 vector로 바꾼다.
4. FAISS 또는 Chroma가 vector와 document를 저장한다.
5. 질문도 embedding vector로 바꾼다.
6. retriever가 top-k document를 선택한다.
7. document text를 context로 합친다.
8. prompt·model·parser chain이 답변을 만든다.
9. UI가 검색 문서·score·답변·history를 표시한다.

각 단계는 별도 완료 조건이다. source load code만으로 embedding·저장·검색·답변 성공을 확정하지 않는다.

## embedding과 의미 검색

Embedding은 text를 숫자 vector로 바꾼다. 비슷한 문장이 vector 공간에서 가까운 방향·위치를 갖도록 사용하는 것이 수업의 핵심 설명이다. 07-27의 문장 vector와 sweet/savory 빵 그림은 개념 예시이며 실제 OpenAI embedding 값이나 dimension 측정값이 아니다.

## cosine similarity·distance·score

Cosine similarity는 두 vector 방향의 유사성을 계산한다. 반면 vector store API가 반환하는 score는 library·설정에 따라 거리일 수 있다. 07-28 Chroma code는 `similarity_search_with_score` 결과를 오름차순 정렬하고 “가까울수록 유사”하다고 주석으로 명시한다. screenshot의 `0.3644`를 cosine similarity 0.3644로 해석하면 안 된다.

07-27 code는 FAISS retriever로 문서를 고른 뒤 query와 각 document를 다시 embedding해 custom cosine 값을 표시한다. 이 표시값과 FAISS 내부 ranking metric이 동일하다고 단정하지 않는다.

## chunk와 overlap

큰 PDF를 통째로 embedding하면 관련 부분만 찾기 어렵다. chunk는 document를 검색 가능한 작은 조각으로 만들고, overlap은 경계에서 끊기는 context를 일부 이어 준다.

07-28 설정은 chunk 300·overlap 50이다. 이 값은 해당 수업 code의 설정일 뿐 최적값이나 token 단위가 아니다. 실제 생성 chunk 수·검색 품질 비교 output은 없다.

## FAISS와 Chroma의 수업상 역할

| 날짜 | source | vector store | persistence code | 실제 artifact |
|---|---|---|---|---|
| 07-27 | SQLite 카페 문서 5개 | FAISS | `save_local("vector_db")` | `index.faiss`·`index.pkl` 미보존 |
| 07-28 | 카페 PDF의 chunk | Chroma | `persist_directory="./rag_from_pdf_db"` | directory 미보존 |

두 구현은 같은 vector RAG 책임을 다른 library로 수행한다. 별도 FAISS vs Chroma Comparison은 원본에 운영 선택·성능·규모 비교가 없으므로 만들지 않았다.

## retriever와 context

Retriever는 질문과 가까운 문서를 top-k로 반환한다. 07-27에는 slider로 1~10 중 k를 고르고, 07-28에는 k=3을 사용한다. 검색 문서를 context로 join하고 “제공된 문서만 참조”하도록 prompt를 구성한다.

Context는 model 입력이지 source citation 자체가 아니다. 어떤 문서를 검색했는지 화면이나 log로 함께 남겨야 답변 근거를 추적할 수 있다.

## 대화 history와 retrieval

07-28 chatbot은 이전 user·assistant message를 `MessagesPlaceholder`에 재주입한다. 화면용 message list와 model용 history는 다른 저장층이다. history는 대화 맥락을 유지하고 retriever는 현재 question과 관련 문서를 찾는다. 둘을 같은 기능으로 보면 안 된다.

## 실제 확인된 결과

- 07-27은 code와 교육 diagram만 있고 SQLite·FAISS·검색·답변 artifact가 없다.
- 07-28은 PDF/Chroma 생성 artifact는 없지만 RAG Streamlit 화면 두 개가 있다.
- 첫 화면에는 메뉴 정리 질문, 검색 문서 3개, 첫 문서 거리 score 0.3644, 초코 케이크와 어울리는 음료 답변이 보인다.
- 둘째 화면에는 네 user turn과 세 assistant answer가 보여 history UI와 후속 질문 문맥을 확인할 수 있다.
- 이 화면을 current environment 재실행·모든 외부 API 성공·비용 측정으로 확대하지 않는다.

## 자주 헷갈리는 점

- vector DB가 있다고 model이 자동으로 검색하지 않는다. retriever 결과를 prompt context에 연결해야 한다.
- embedding client 생성과 embedding API 성공은 다르다.
- `save_local`·persist call과 물리 파일 존재는 다르다.
- top-k가 클수록 항상 좋지 않다. 관련 없는 context도 늘 수 있다.
- RAG는 fine-tuning과 다르다. model parameter 대신 외부 context를 바꾼다.
- [[concepts/search-crawl-context-llm-pipeline|07-29~30 web search 방식]]은 외부 문서를 가져와 context로 쓴다는 목적은 같지만 embedding·vector store가 없는 pipeline이다.

## 관련 개념

- [[summaries/2026-07-27-rag-embedding-faiss-cafe-chatbot|2026-07-27 RAG·Embedding·FAISS 카페 챗봇]]
- [[summaries/2026-07-28-pdf-chroma-rag-chat-history|2026-07-28 PDF·Chroma RAG와 대화 history]]
- [[concepts/langchain-lcel-output-parser|LangChain LCEL과 Output Parser]]
- [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]
- [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]]
- [[entities/langchain|LangChain]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.27(월)/2026.07.27(월).md`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727093946.png`
- `raw/KoreaICT/12. LLM/2026.07.27(월)/첨부파일/Pasted image 20260727101133.png`
- `raw/KoreaICT/12. LLM/2026.07.28(화)/2026.07.28(화).md`
- `raw/KoreaICT/12. LLM/2026.07.28(화)/첨부파일/Pasted image 20260728094006.png`
- `raw/KoreaICT/12. LLM/2026.07.28(화)/첨부파일/Pasted image 20260728094021.png`
