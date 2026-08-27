---
title: 2026-07-25 LangChain LCEL·구조화 출력·대화 메모리
created: 2026-07-31
updated: 2026-07-31
type: summary
tags: [python, curriculum, study-log]
sources:
  - raw/KoreaICT/12. LLM/2026.07.25(토)/2026.07.25(토).md
  - raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/KakaoTalk_20260725_120211479.png
  - raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725093905.png
  - raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725094156.png
  - raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725094540.png
  - raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725111440.png
  - raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725121252.png
  - raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725142948.png
status: growing
confidence: high
---

# 2026-07-25 LangChain LCEL·구조화 출력·대화 메모리

## 한 줄 요약

[[entities/langchain|LangChain]]을 prompt·model·parser·memory를 연결하는 workflow로 배우고, LCEL chain의 문자열/JSON/Pydantic 출력과 batch·structured output을 작성한 뒤 [[entities/streamlit|Streamlit]] 카페 chatbot에서 여러 turn의 대화와 기억을 화면으로 확인한 날이다.

## 이전 날짜에서 이어받은 것

[[summaries/2026-07-24-streamlit-function-calling-sqlite|07-24]]는 직접 OpenAI client와 Python 분기문으로 tool을 실행하고 Streamlit widget을 만들었다. 이날은 반복되는 prompt·model·출력 변환·history 책임을 LangChain component로 분리하고 `|`로 조립했다.

## 전체 수업 순서

| 구간 | 입력 → 처리 → 결과 | 근거 수준 |
|---|---|---|
| 1교시 이론 | user input → prompt template → LLM → output parser | workflow·LCEL 설명 그림 |
| 1~3교시 Cafe chain | role/question → ChatPromptTemplate → ChatOpenAI → string·JSON parser | code와 token metadata·문자열/field output 보존 |
| 4교시 LCEL 확장 | message/template → invoke·batch·structured output | code와 구조 설명 screenshot, 독립 console output은 없음 |
| 5~7교시 Streamlit chat | chat input → `RunnableWithMessageHistory.stream` → chunk 누적·history 저장 | code와 실제 multi-turn browser screenshot |
| 8교시 | 자습 | 결과 없음 |

## LangChain workflow와 LCEL

수업은 LangChain을 prompt template, model, parser, memory, RAG, tool을 이어 주는 framework로 설명했다. [[concepts/langchain-lcel-output-parser|LCEL과 Output Parser]]에서 `prompt_template | model | parser`는 앞 단계 출력을 다음 단계 입력으로 전달한다.

`langchain_barista_at_cafe_new.py`는 role별 system prompt와 question을 template 변수로 넣고 두 chain을 만든다. `StrOutputParser`는 model message에서 text를 꺼내고, `JsonOutputParser(pydantic_object=Advice)`는 recommendation·reason·method field를 요구한다. 보존 output에는 바리스타와 한의사 역할 각각의 문자열 답변과 세 field 값이 있다.

## 실제 보존된 model output

첫 Cafe response 객체에는 completion 100, prompt 53, total 153 token과 `finish_reason='length'`가 보존돼 있다. 즉 호출과 metadata 반환은 확인되지만 답변이 token 상한에서 잘렸다는 상태도 함께 읽어야 한다. 이어지는 역할별 output에서는 string 답변과 JSON parser 결과가 출력돼 있다. 한의사 string은 원본 기록 자체가 문장 중간에서 끝나므로 완전한 응답으로 복원하지 않는다.

이 출력은 해당 호출의 실행 근거다. interpreter에 표시된 package version 문구는 설치 지시이며 설치 목록 screenshot이나 현재 환경 재현 결과는 아니다.

## invoke·batch·structured output

`lcel_in_cafe_new.py`는 같은 model 호출을 네 단계로 확장한다.

1. raw AI message와 `StrOutputParser` 적용 후 string을 비교한다.
2. `model | parser`와 `prompt | model | parser` chain을 만든다.
3. 카페와 중국집 두 input dictionary를 `batch`로 처리하도록 작성한다.
4. `CafeResponse(answer, emotion)`를 `with_structured_output`에 넘겨 schema를 강제한다.

code는 네 경로를 모두 포함하지만 해당 파일의 console 결과는 원본에 없다. 첨부 그림은 chain과 structured output의 개념/구조를 설명하며 모든 invoke·batch가 성공했다는 독립 log는 아니다.

## Streamlit 카페 chatbot

`langchain_cafe_chatting_streamlit_new.py`는 두 저장층을 둔다.

- `st.session_state.messages`: 화면에 다시 그릴 system·user·assistant message
- `SESSION_STORE`의 `InMemoryChatMessageHistory`: session ID별 model history

`RunnableWithMessageHistory`에 고정 session ID를 전달하고 streaming chunk를 `ai_response_bucket`에 누적해 화면에 표시한다. 첨부 browser 화면은 케이크 유무 → 어울리는 음료 → “아까 추천해 준 커피”의 후속 질문에서 에스프레소·카푸치노를 다시 언급한다. 따라서 여러 turn UI와 앞 응답을 이용한 문맥 유지가 screenshot 범위에서 확인된다.

다만 화면에 표시된 카페 직원 system 문구와 model에 실제 전달되는 history는 같은 저장소가 아니다. `st.session_state.messages`에는 `SystemMessage`가 있지만, `RunnableWithMessageHistory.stream()`에는 현재 user message만 전달되고 새 `InMemoryChatMessageHistory`에도 system message를 넣지 않는다. 따라서 screenshot은 이전 user/assistant turn의 문맥 유지는 보여 주지만, 화면의 system prompt가 model에 적용됐다는 증거는 아니다.

## 코드·화면·미완성 경계

- Chatbot screenshot은 실제 browser rendering과 multi-turn text를 보여 주지만 network log·token·session 간 격리 테스트까지 증명하지 않는다.
- sidebar 초기화 code는 두 history 저장층을 비우고 rerun하도록 작성됐지만 초기화 후 화면 결과는 없다.
- 화면용 messages의 첫 system message도 chat bubble로 표시된다. screenshot 좌상단의 카페 직원 역할 문구가 이 code와 대응한다.
- 문자열 Cafe chain은 상세 역할 문장을 화면에 출력하지만 `str_chain.invoke()`의 `system_role`에는 `system_prompt`가 아니라 `your_role` 한 단어를 전달한다. 표시된 prompt와 실제 model 입력이 다를 수 있다.
- model 생성에는 `api_key`를 명시적으로 넘기지 않는다. 외부 environment의 자동 인식 가능성은 있지만 실제 key 주입 경로는 screenshot만으로 확정하지 않는다.
- 고정 session ID 한 개를 쓰므로 여러 사용자 동시 격리까지 검증한 것은 아니다.
- 의료 역할 답변은 role 출력 예시이지 의학적 검증 자료가 아니다.

## 첨부 artifact 판정

7개 PNG는 함수형 pipeline·일상 chain·workflow·LCEL 구성·structured output 설명도와 실제 Cafe Chatbot 화면을 포함한다. 14:29 화면만 여러 turn의 browser artifact로 직접 실행 근거가 강하고, 나머지는 교육 도식·구조 설명이다.

## 다음 날짜로 이어진 것

[[summaries/2026-07-27-rag-embedding-faiss-cafe-chatbot|07-27]]에는 prompt·model·parser chain 앞에 SQLite 문서, embedding, FAISS retriever를 붙여 vector RAG로 확장한다. 이날의 message history와 Streamlit 구성은 [[summaries/2026-07-28-pdf-chroma-rag-chat-history|07-28]] PDF RAG chatbot에서 다시 사용된다.

## 관련 페이지

- [[entities/langchain|LangChain]]
- [[entities/streamlit|Streamlit]]
- [[concepts/langchain-lcel-output-parser|LangChain LCEL과 Output Parser]]
- [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]
- [[concepts/vector-rag-embedding-retrieval|Vector RAG의 embedding·vector store·retrieval]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.25(토)/2026.07.25(토).md`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/KakaoTalk_20260725_120211479.png`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725093905.png`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725094156.png`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725094540.png`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725111440.png`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725121252.png`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725142948.png`
