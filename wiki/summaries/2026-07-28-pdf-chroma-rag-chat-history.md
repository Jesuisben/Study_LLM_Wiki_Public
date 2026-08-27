---
title: 2026-07-28 PDF·Chroma RAG와 대화 history
created: 2026-07-31
updated: 2026-07-31
type: summary
tags: [python, curriculum, study-log]
sources:
  - raw/KoreaICT/12. LLM/2026.07.28(화)/2026.07.28(화).md
  - raw/KoreaICT/12. LLM/2026.07.28(화)/첨부파일/Pasted image 20260728094006.png
  - raw/KoreaICT/12. LLM/2026.07.28(화)/첨부파일/Pasted image 20260728094021.png
status: growing
confidence: high
---

# 2026-07-28 PDF·Chroma RAG와 대화 history

## 한 줄 요약

PDF를 LangChain Document로 읽고 300자 chunk·50자 overlap으로 나눈 뒤 OpenAI embedding을 persisted Chroma에 저장하는 code를 작성하고, 검색 문서·거리 score·대화 history를 prompt에 넣는 Streamlit RAG chatbot의 실제 화면 두 종류를 확인한 날이다.

## 이전 날짜에서 이어받은 것

[[summaries/2026-07-27-rag-embedding-faiss-cafe-chatbot|07-27]]의 SQLite→FAISS RAG를 PDF→Chroma로 바꿨다. 저장 source와 vector store 구현은 달라졌지만 [[concepts/vector-rag-embedding-retrieval|load → split → embed → store → retrieve → context → generate]] 책임은 유지된다. [[concepts/llm-conversation-history-context|history 저장과 prompt 재주입]]도 이날 실제 chain에 결합된다.

## 전체 수업 순서

| 구간 | 입력 → 처리 → 결과 | 근거 수준 |
|---|---|---|
| 1교시 | PyPDFLoader·PyMuPDFLoader 이론과 package 준비 | 비교 설명·설치 지시, 설치 log 없음 |
| 2교시 전반 | 카페 PDF → PyMuPDF load → chunk → embedding → Chroma persist | code 작성, stdout·DB 폴더 미보존 |
| 2교시 중반 | Chroma load → documents·metadata·embedding 조회 | code 작성, redirect 결과 파일 미보존 |
| 2~6교시 | question → similarity search → history+context prompt → answer | code와 실제 Streamlit screenshot 2개 |
| 7~8교시 | 자습 | 결과 없음 |

## PDF loader의 책임과 경계

수업 표는 PyPDFLoader와 PyMuPDFLoader의 속도·레이아웃·한글 처리 차이를 설명하고, `load()`와 `lazy_load()`를 구분한다. 이것은 교재의 일반 비교이며 이날 두 loader를 같은 PDF로 benchmark한 결과가 아니다. 실제 code는 PyMuPDFLoader 하나를 사용한다. 스캔 PDF OCR, 복잡한 표, 이미지 추출 품질도 직접 검증하지 않았다.

## PDF → Chroma 생성 흐름

`rag_01_create_vector_db_new.py`는 `커피 매장 메뉴 및 이용 정보.pdf`를 load하고 `RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)`로 나눈다. `OpenAIEmbeddings`와 `Chroma.from_documents(..., persist_directory="./rag_from_pdf_db")`를 호출해 저장하도록 작성한다.

`rag_02_read_vector_db_new.py`는 같은 directory를 열어 ids·documents·metadata·embeddings를 가져오고 vector 일부와 차원 수를 출력하도록 작성됐다. 그러나 원본에는 실제 “문서 수/chunk 수/저장 완료/총 데이터/차원” stdout, redirect 결과 text, PDF 원본, Chroma directory가 없다. 따라서 load·embedding·persist call의 존재만 확인한다.

## RAG chatbot의 입력·처리·결과

두 Streamlit variant 모두 persisted Chroma와 ChatOpenAI를 cache하고, question으로 유사 문서 3개를 얻어 context를 만든다. `MessagesPlaceholder`에는 `InMemoryChatMessageHistory.messages`를 실제 invoke input으로 넣는다. 답을 받은 뒤 user와 assistant message를 history에 추가한다.

첫 variant는 최신 질문, 검색 문서와 거리 score, AI 답변을 중심으로 보여 준다. screenshot에는 메뉴 정리 질문, 세 검색 문서 중 첫 문서의 `0.3644` 점수, 초코 케이크와 아메리카노·콜드브루 추천 답변이 보인다. 원본 code가 명시하듯 Chroma의 이 값은 작을수록 가까운 거리로 읽어야 하며 곧바로 cosine similarity로 부르지 않는다.

두 번째 variant는 화면용 `messages` list를 별도로 두어 전체 user/assistant turn을 ChatGPT 스타일로 다시 그린다. screenshot에는 초코 케이크 음료 → 커피 특징 → 비슷한 디저트 → 더 달지 않은 조합의 연속 대화가 보인다. 이는 browser rendering과 여러 turn 보존을 보여 준다.

단, 마지막 “더 달지 않은 조합” 사용자 message 뒤에는 AI 답변이 보이지 않는다. 생성 중 캡처인지 오류·중단인지는 원본만으로 확정할 수 없으므로 마지막 turn까지 완료된 대화로 판정하지 않는다.

## 코드·화면·artifact·미완성 경계

- 두 screenshot은 검색·답변·history UI가 실제로 표시된 강한 근거다.
- screenshot이 있다는 사실은 PDF load부터 Chroma 생성까지 같은 실행에서 모두 재현됐음을 증명하지 않는다. vector DB artifact 자체는 날짜 폴더에 없다.
- 첫 화면의 문서 score와 답변은 해당 화면 상태의 결과지만 전체 3개 문서는 접혀 있어 내용 전부를 검증할 수 없다.
- 두 번째 화면은 대화 history를 증명하지만 매 turn의 retrieval 문서·score를 화면에 보이지 않는다.
- `rag_03_chatbot_rag.py`는 원본에서 `패스`이며 별도 console 구현 근거가 없다.
- DB 생성·조회는 `langchain_chroma.Chroma`, Streamlit variant는 `langchain_community.vectorstores.Chroma`를 사용한다. 같은 저장소를 읽으려는 의도는 보이지만 package version별 호환 여부를 실행으로 확인하지 않았다.
- loader·embedding·model 객체 생성, API key 조회, Chroma load, Streamlit rendering은 서로 다른 완료 상태다.
- `max_tokens`와 `max_completion_tokens`가 variant별로 다르지만 token usage·비용·성능 비교는 없다.

## 다음 날짜로 이어진 것

[[summaries/2026-07-29-duckduckgo-webbaseloader-search-preparation|07-29]]에는 local PDF/Chroma를 넘어 DuckDuckGo가 찾은 URL을 WebBaseLoader나 crawler로 full text Document로 바꾸는 검색 pipeline을 시작한다. [[summaries/2026-07-30-llm-web-search-youtube-pipeline|07-30]]에는 검색·크롤링·LLM 답변 모듈을 더 채우고 YouTube 자막 source로 확장한다.

## 관련 페이지

- [[concepts/vector-rag-embedding-retrieval|Vector RAG의 embedding·vector store·retrieval]]
- [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]
- [[entities/langchain|LangChain]]
- [[entities/streamlit|Streamlit]]
- [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.28(화)/2026.07.28(화).md`
- `raw/KoreaICT/12. LLM/2026.07.28(화)/첨부파일/Pasted image 20260728094006.png`
- `raw/KoreaICT/12. LLM/2026.07.28(화)/첨부파일/Pasted image 20260728094021.png`
