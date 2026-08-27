---
title: LangChain LCEL과 Output Parser
created: 2026-07-31
updated: 2026-08-05
type: concept
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.07.25(토)/2026.07.25(토).md
  - raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725093905.png
  - raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725094540.png
  - raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725111440.png
  - raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725121252.png
  - raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md
status: growing
confidence: high
---

# LangChain LCEL과 Output Parser

## 정의

LangChain Expression Language(LCEL)는 prompt, model, parser 같은 runnable component를 `|`로 연결하는 선언적 조립 방식이다. Output Parser는 model의 message/text를 application이 사용할 string·JSON·schema 객체 형태로 바꾸거나 검증하는 마지막 단계다.

## 왜 중요한가

직접 API code에서는 prompt 작성, model 호출, response 중첩 접근, JSON parsing을 한 함수에 섞기 쉽다. LCEL은 각 단계의 입력과 출력을 분리해 같은 model에 parser만 바꾸거나, 같은 chain을 invoke·batch·stream 방식으로 실행할 수 있게 한다. 이후 [[concepts/vector-rag-embedding-retrieval|vector RAG]]와 [[concepts/search-crawl-context-llm-pipeline|웹 검색 context]]도 retrieval 결과를 prompt 앞에 추가한 같은 pipeline 관점으로 읽을 수 있다.

## 기본 workflow

1. User Input: 아직 template에 들어가지 않은 질문·명령이다.
2. Prompt Template: role·context·constraint와 variable을 결합한다.
3. LLM: 완성된 message를 받아 model response를 만든다.
4. Output Parser: response를 string·JSON·schema 형태로 변환한다.

수업 도식은 이 순서를 보여 주며, 실제 code는 `prompt_template | model | str_parser`와 `prompt_template | model | json_parser`로 구현한다.

## Prompt Template의 책임

`ChatPromptTemplate.from_messages`는 role과 content template을 가진다. `{system_role}`, `{question}`, `{place}`, `{role}`, `{menu}` 같은 variable은 `invoke` dictionary에서 채운다. template 정의 때 braces를 쓰는 것과 invoke 값에 다시 braces를 넣는 것은 다르다.

Template은 반복되는 message 구조를 줄이지만 model 호출 성공이나 출력 형식 준수를 보장하지 않는다. variable 누락·이름 불일치는 invoke 단계 오류가 된다.

## parser별 출력

| 방식 | 결과 | 수업에서 확인된 범위 |
|---|---|---|
| parser 없음 | AI message와 metadata | Cafe response 객체·token metadata 보존 |
| `StrOutputParser` | 최종 text string | 역할별 string output 보존 |
| `JsonOutputParser`+Pydantic schema | dictionary처럼 접근하는 field 구조 | recommendation·reason·method output 보존 |
| `with_structured_output(CafeResponse)` | schema를 따르는 Pydantic 객체 의도 | code 작성, 해당 console output 없음 |

Pydantic `BaseModel`과 `Field`는 field 이름·type·설명을 선언한다. schema를 제공해도 model output parsing 실패 가능성은 있으므로 예외 처리와 validation 결과를 확인해야 한다.

## invoke·batch·stream

- `invoke`: 한 input을 처리해 한 결과를 받는다.
- `batch`: 여러 input dictionary를 같은 chain에 전달한다.
- `stream`: model chunk를 순서대로 받아 UI에 점진적으로 표시한다.

07-25 code에는 세 방식이 모두 있다. Cafe Chatbot screenshot은 streaming 결과가 browser에 표시된 근거지만, LCEL 예제의 batch 결과 text는 원본에 없다.

## LCEL과 Function Calling의 차이

[[concepts/llm-function-calling-tool-execution|Function Calling]]은 model이 외부 함수를 선택하고 application이 실행 결과를 다시 보내는 orchestration이다. LCEL은 component의 데이터 흐름을 조립하는 표현 방식이다. 둘은 함께 쓸 수 있지만 `prompt | model | parser`만으로 DB 함수 실행이 생기지는 않는다.

## LCEL과 RAG의 연결

07-27~28 RAG code는 retriever가 고른 document를 context string으로 만든 뒤 `prompt | model | parser`를 실행한다. 07-29~30 web search code도 URL·article text를 context로 바꾸려 한다. 즉 retrieval은 LCEL 바깥 application 단계일 수도 있고 별도 runnable로 chain에 들어갈 수도 있지만, 수업 code에서 확인된 범위만 구분한다.

## Agent의 Structured Output으로 확장

08-04 Travel Agent에서는 `prompt | model.with_structured_output(Task)`로 Supervisor의 다음 Agent 선택을 받고, Planner에서는 `TripPlan` 객체를 반환받도록 구성했다. 이는 07-25에 연습한 Pydantic structured output을 실제 Agent State와 task history에 연결한 후속 단계다.

다만 `Task.agent`가 구조화돼 반환되는 것과 LangGraph가 해당 Agent Node로 이동하는 것은 별도다. 이날 graph는 Supervisor 다음을 Planner로 고정해 structured selection을 Conditional Edge에 사용하지 않았다. 자세한 경계는 [[concepts/llm-agent-supervisor-routing|LLM Agent Supervisor와 작업 라우팅]]이 맡는다.

## 실행 결과와 미완성 경계

- 07-25 Cafe chain에는 실제 response·token·string·JSON field output이 있다.
- 첫 response는 `finish_reason='length'`이므로 text가 token 상한에서 끝난 상태다.
- `lcel_in_cafe_new.py`의 raw message/parser/invoke/batch/structured output code에는 독립 결과가 없다.
- Streamlit Cafe Chatbot은 여러 turn 화면을 보존하지만 package 설치·API key 주입·token usage를 화면에서 증명하지 않는다.
- parser가 JSON을 반환했다고 그 field 내용의 사실성까지 검증되는 것은 아니다.

## 자주 헷갈리는 점

- `|`는 Python bitwise OR의 일반 의미가 아니라 LangChain runnable이 overload한 조립 표현이다.
- parser는 model을 다시 학습시키지 않는다.
- JSON 형태를 요청하는 prompt와 실제 schema validation은 같은 완료 상태가 아니다.
- string parser를 썼다고 token metadata가 사라진 원본 response를 별도로 보존한 것은 아니다.
- Pydantic은 Java generic보다는 runtime data validation·schema 표현 책임으로 이해하는 편이 정확하다.
- structured output schema가 맞아도 그 값을 application의 routing·DB·API 동작에 연결했는지는 별도로 확인해야 한다.

## 관련 개념

- [[summaries/2026-07-25-langchain-lcel-structured-output-chat-memory|2026-07-25 LangChain LCEL·구조화 출력·대화 메모리]]
- [[entities/langchain|LangChain]]
- [[concepts/llm-prompt-engineering-patterns|LLM 프롬프트 엔지니어링 패턴]]
- [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]
- [[concepts/vector-rag-embedding-retrieval|Vector RAG의 embedding·vector store·retrieval]]
- [[summaries/2026-08-04-travel-agent-supervisor-planner|2026-08-04 Travel Agent Supervisor와 Planner]]
- [[concepts/llm-agent-supervisor-routing|LLM Agent Supervisor와 작업 라우팅]]
- [[entities/langgraph|LangGraph]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.25(토)/2026.07.25(토).md`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725093905.png`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725094540.png`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725111440.png`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/첨부파일/Pasted image 20260725121252.png`
- `raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md`
