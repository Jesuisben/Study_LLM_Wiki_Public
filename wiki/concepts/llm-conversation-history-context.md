---
title: LLM 대화 history와 문맥 유지
created: 2026-07-31
updated: 2026-07-31
type: concept
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/2026.07.23(목) - 시작.md
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723154256.png
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723154312.png
  - raw/KoreaICT/12. LLM/2026.07.25(토)/2026.07.25(토).md
  - raw/KoreaICT/12. LLM/2026.07.28(화)/2026.07.28(화).md
status: growing
confidence: high
---

# LLM 대화 history와 문맥 유지

## 정의

LLM API의 대화 문맥은 client가 이전 user·assistant message를 다음 request에 다시 포함해 유지한다. model이 API 호출 사이의 Python 변수나 terminal 대화를 스스로 기억하는 것이 아니라, application이 history를 저장하고 재전송하는 구조다.

## 왜 중요한가

“다음 달 제주도 여행을 가려고 해” 다음에 “2박 3일 일정으로 추천해 줘”라고 묻는 두 번째 문장에는 목적지가 없다. 이전 발화를 함께 보내야 “그 일정”이 제주도를 뜻한다는 context가 생긴다. 챗봇·상담·학습 tutor에서 자연스러운 후속 질문을 처리하려면 이 상태 관리가 필요하다.

## single-turn의 입력 → 처리 → 결과

2026-07-23 실습의 `single_turn_chat()`은 loop를 돌 때마다 messages를 새로 만든다.

1. system tutor 지시를 넣는다.
2. 현재 user input 한 건만 넣는다.
3. [[entities/openai-api|OpenAI API]]를 호출한다.
4. answer를 출력하지만 다음 request용 messages에는 보존하지 않는다.

보존된 output에서 첫 답은 제주도 관광지를 언급했다. 그러나 두 번째 “2박 3일 일정” 요청에는 제주도가 전달되지 않아 서울 일정이 나왔다. 이는 model 전체 능력의 실패라기보다 application이 필요한 context를 보내지 않은 결과다.

## multi-turn의 입력 → 처리 → 결과

`multi_turn_chat()`은 system message를 가진 messages list를 loop 밖에서 한 번 만들고 다음 순서로 누적한다.

1. 새 user input을 append한다.
2. 누적 messages 전체로 API를 호출한다.
3. 받은 assistant answer도 append한다.
4. 다음 user input 때 1~3을 반복한다.
5. 종료 시 system부터 마지막 assistant까지 history를 출력한다.

실제 output은 두 번째 요청에서 제주도의 2박 3일 일정을 이어 답했고, 종료 뒤 System 1건·User 2건·Assistant 2건을 순서대로 표시했다. 따라서 이 실습에는 history code뿐 아니라 문맥 유지 결과가 text로 보존돼 있다.

## 그림과 실제 output의 경계

첨부 3-turn 그림은 토요일 카페 약속이 시청역 근처·오후 2시로 구체화되고, 세 번째 발화가 지각 가능성을 앞선 약속에 연결하는 구조를 보여 준다. Chatbot 화면은 “나는 홍길동” 다음 “내 누군지 아니?”에 앞 이름을 사용한 UI 예시다.

두 이미지는 multi-turn 개념을 시각화하지만 독립된 OpenAI request log나 저장된 application artifact로 세지 않는다. 실제 실행 근거는 제주도 single/multi-turn text output이다.

## history를 구성하는 role

| role | 대화에서의 책임 | history에서의 위치 |
|---|---|---|
| system | 전체 역할·원칙·출력 제한 | 대개 첫 message로 유지 |
| user | 질문·추가 정보·후속 요청 | turn마다 append |
| assistant | model이 앞에서 한 응답 | 다음 요청의 문맥으로 append |

assistant message를 화면에 보여 주는 것만으로는 부족하다. 다음 API request의 messages에 실제로 포함해야 model 입력이 된다.

## context window와 history 절단

원본은 최근 message 6개만 남기는 방법을 출력 token 사용량 절감 항목으로 제시한다. history를 줄이면 request 입력 길이와 처리 부담을 줄일 수 있지만, 오래된 이름·조건·합의도 함께 사라질 수 있다.

따라서 단순 절단은 다음 trade-off를 가진다.

- 장점: 오래된 대화와 잡음을 줄이고 입력 크기를 제한
- 위험: 후속 질문에 필요한 사실과 system message를 잃을 수 있음
- 확인할 것: 어떤 role을 유지하는지, user/assistant turn이 중간에서 끊기지 않는지, 삭제된 정보가 필요한지

이날은 절단 code만 제시됐고 전후 token·비용·답변 품질 측정 결과는 없다.

## 2026-07-25·07-28에서의 실제 연결

[[summaries/2026-07-25-langchain-lcel-structured-output-chat-memory|07-25]] 카페 chatbot은 `RunnableWithMessageHistory`와 session ID별 `InMemoryChatMessageHistory`를 사용하고, 별도의 `st.session_state.messages`로 화면을 다시 그렸다. 실제 screenshot은 “아까 추천해 준 커피”가 앞 답변을 이어받는 여러 turn을 보여 준다.

[[summaries/2026-07-28-pdf-chroma-rag-chat-history|07-28]] PDF RAG chatbot은 `MessagesPlaceholder`에 history message를 직접 넣고, 답변 뒤 user·assistant message를 추가했다. screenshot은 여러 질문·답변이 화면에 남은 상태를 보여 주지만 session 간 격리·영속 DB 저장까지 증명하지 않는다.

## 2026-07-30과의 연결

후속 [[summaries/2026-07-30-llm-web-search-youtube-pipeline|2026-07-30 수업]]은 `InMemoryChatMessageHistory`에 질문·답을 저장했다. 그러나 [[entities/langchain|LangChain]] prompt 호출에는 저장된 history 전체가 다시 주입되지 않았다. 07-23의 Python list는 저장과 재전송을 함께 했지만, 07-30 code는 저장소가 있어도 prompt 연결이 빠진 상태다.

이 비교는 **저장소 존재 → append → 다음 request 입력**이 각각 다른 완료 조건임을 보여 준다.

## 자주 헷갈리는 점

- stateless는 model이 아무 context도 처리하지 못한다는 뜻이 아니다. 한 request 안에 전달된 context는 처리한다.
- Python list에 저장했다고 OpenAI server가 자동으로 다음 요청을 연결하지 않는다.
- 화면에 지난 대화가 보인다고 model 입력에도 포함됐다고 단정할 수 없다.
- 모든 history를 무한히 보내면 비용·context limit·오래된 지시 충돌 문제가 생길 수 있다.
- history는 사실 검증 장치가 아니다. 이전 assistant가 틀린 내용을 말했다면 그 오류도 다음 context로 전달될 수 있다.

## 관련 개념

- [[summaries/2026-07-23-llm-openai-prompt-conversation|2026-07-23 LLM 입문과 OpenAI API·프롬프트·대화 맥락]]
- [[concepts/llm-prompt-engineering-patterns|LLM 프롬프트 엔지니어링 패턴]]
- [[entities/openai-api|OpenAI API]]
- [[entities/langchain|LangChain]]
- [[entities/streamlit|Streamlit]]
- [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/2026.07.23(목) - 시작.md`
- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723154256.png`
- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723154312.png`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/2026.07.25(토).md`
- `raw/KoreaICT/12. LLM/2026.07.28(화)/2026.07.28(화).md`
