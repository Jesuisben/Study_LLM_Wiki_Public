---
title: OpenAI API
created: 2026-07-31
updated: 2026-08-05
type: entity
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/2026.07.23(목) - 시작.md
  - raw/KoreaICT/12. LLM/2026.07.24(금)/2026.07.24(금).md
  - raw/KoreaICT/12. LLM/2026.07.31(금)/2026.07.31(금).md
  - raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md
status: growing
confidence: high
---

# OpenAI API

## 무엇인가

OpenAI API는 application이 model·message·생성 옵션을 network request로 보내고 생성된 text와 metadata를 받는 interface다. 이 위키에서는 2026-07-23 LLM 첫 수업에서 Python `openai` client로 Chat Completions와 Responses API를 호출하며 처음 직접 사용했다.

## 이 위키에서의 맥락

앞선 Machine Learning 수업은 [[entities/scikit-learn|scikit-learn]]·[[entities/keras|Keras]]로 local code에서 data를 전처리하고 model을 fit·evaluate했다. LLM 첫날은 이미 제공되는 대형 model에 prompt를 보내 inference 결과를 받았다. 즉 Python은 계속 실행 언어지만, parameter 학습보다 **API client·request message·response parsing·secret 관리**가 중심으로 이동했다.

후속 2026-07-30에는 [[entities/langchain|LangChain]]의 `ChatOpenAI`가 같은 외부 model 호출을 prompt chain 안에 감쌌다. 직접 OpenAI client 사용과 LangChain abstraction은 같은 API application 흐름의 서로 다른 층이다.

## client와 credential

수업 code는 프로젝트 밖 `.env`에서 `OPENAI_API_KEY`를 읽고 `OpenAI(api_key=api_key)` client를 만든다. `env_util.py`는 key 한 개·여러 개 조회와 masking 출력을 분리했다.

- `.env` 경로를 code와 물리적으로 분리한 것은 accidental Git commit 위험을 줄이는 방어층이다.
- 원본의 `OPENAI_API_KEY={OPENAI_API_KEY}`는 실제 secret이 아니라 placeholder다.
- masking output은 secret 전체 비노출에 도움을 주지만, 일부 문자열도 log·화면에 남길 필요가 있는지 별도로 판단해야 한다.
- API key 생성·billing 입력 절차는 기록됐지만 key 발급 화면·결제 완료·잔액·과금 내역은 보존되지 않았다.

## 2026-07-23 요청 구조

### Chat Completions

- model: `gpt-4o` 또는 temperature 실습의 `gpt-4.1-nano`
- input: system/user/assistant dictionary를 담은 messages list
- 생성 설정: temperature와 `max_tokens` 또는 `max_completion_tokens`
- text 읽기: 첫 choice의 message content
- metadata: finish reason, model, token usage 등

### Responses API

- model: `gpt-5-nano`
- system 성격: `instructions`
- user 요청: `input`
- text 읽기: `response.output_text`
- response에는 reasoning item·output message·status 같은 중첩 구조도 기록됨

자세한 선택 축은 [[comparisons/openai-chat-completions-vs-responses-api|OpenAI Chat Completions vs Responses API]]가 맡는다.

## 실제로 보존된 결과

| 실습 | 보존된 실행 증거 | 확인 가능한 범위 |
|---|---|---|
| 월드컵 Chat Completions | 아르헨티나 답변, `stop`, 30/52/82 token | 해당 request의 응답과 usage |
| temperature 0/1/2 | 세 text output | 한 prompt에서 출력 차이 관찰 |
| Responses API | `status='completed'`, 한 문장 `output_text` | 해당 request 완료와 text 접근 |
| role prompting | 바리스타·한의사 응답 | system role별 표현 차이 |
| few-shot | zero/few-shot “모자” 응답 | example에 따른 형식 차이 |
| single/multi-turn | 제주 문맥 유실·유지와 history 출력 | messages 누적 효과 |

이는 source code만 있는 상태보다 강한 근거다. 그러나 현재 환경에서 재호출한 결과, package 설치 전체, API key·billing 상태, model availability를 증명하지 않는다.

## 주요 생성 옵션

- `model`: 호출할 model 이름
- `messages` 또는 `input`: model에 전달할 대화·작업
- `temperature`: 생성 결과의 randomness 경향
- token 상한: 생성 가능한 출력 길이 제한
- `tools`·`tool_choice`: model이 사용할 수 있는 함수 설명과 선택 정책
- `stream`: 전체 응답 또는 chunk iterator 방식 선택

원본은 `tools`, `tool_choice`, streaming을 이론으로 설명했지만 이날 함수 호출이나 chunk output은 보존하지 않았다. 따라서 개념 소개와 실습 완료를 분리한다.

## 비스트리밍과 스트리밍

비스트리밍은 전체 응답이 준비된 뒤 한 객체로 받는다. 이날 보존된 ChatCompletion·Response output은 이 방식이다. 스트리밍은 생성되는 chunk를 iterator로 순차 처리한다고 설명했지만 stream code·실행 output·UI는 없다.

## 완료 조건

1. key 값이 process environment에서 조회된다.
2. client가 request를 구성한다.
3. network/API 인증과 model 처리가 성공한다.
4. response status·choice/output 구조를 읽는다.
5. text와 usage를 application이 표시·저장한다.
6. 필요하면 오류·rate limit·비용·stream 중단을 처리한다.

1~2단계 code만으로 3~6단계를 성공했다고 쓰지 않는다. 반대로 실제 text와 metadata가 보존된 실습은 해당 request의 3~5단계 근거로 사용할 수 있다.

## 자주 헷갈리는 점

- API client 설치와 API 호출 성공은 다르다.
- model 이름을 code에 적는 것과 해당 account에서 실제 사용할 수 있는지는 다르다.
- `max_tokens`는 출력 상한이지 총 request 비용 전체나 입력 token을 직접 제한하는 값이 아니다.
- temperature가 높다고 항상 창의적이고 유용한 답이 나오지는 않는다.
- token usage는 특정 request의 측정값이며 다른 prompt·model의 비용으로 일반화할 수 없다.
- OpenAI API가 대화 history를 application 대신 자동 관리한다고 가정하면 안 된다. 자세한 구조는 [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]에서 다룬다.

## 학습 이력

### 2026-07-23

- 외부 `.env`와 utility 기반 API key 조회·masking을 준비했다.
- Chat Completions와 Responses API의 request/response를 작성하고 여러 text output을 보존했다.
- temperature·role·few-shot·single/multi-turn을 같은 API 기반으로 비교했다.
- tool·stream은 이론 소개에 머물렀다.

### 2026-07-24 Function Calling

- 자연어 상품 조회·추가 요청을 Chat Completions tool call로 받고 Python·SQLite 함수에 dispatch했다.
- 조회·추가 tool call과 최종 text가 보존됐고 HDD insert 뒤 DB grid도 남았다.
- model의 함수 선택과 application의 실제 실행·DB commit·tool 결과 재전송을 서로 다른 완료 상태로 구분한다. 자세한 흐름은 [[concepts/llm-function-calling-tool-execution|LLM Function Calling과 tool 실행 루프]]가 맡는다.

### 2026-07-30 후속

- [[concepts/search-crawl-context-llm-pipeline|웹 검색·크롤링 context]]를 ChatOpenAI prompt에 넣는 code로 확장했다.
- 해당 날짜에는 실제 model response artifact가 없어 07-23의 보존 output과 근거 수준이 다르다.

### 2026-07-31 YouTube 요약

- ChatOpenAI `gpt-4o-mini`를 `create_stuff_documents_chain`에 연결해 YouTube 자막 chunk의 주제·분위기·인물·쟁점을 요약하도록 작성했다.
- utility가 전달받은 API key를 그대로 출력하므로 실제 실행 시 secret log 노출 위험이 있다.
- model response·token usage·비용·오류 output은 보존되지 않아 API 호출 성공으로 확정하지 않는다.

### 2026-08-04 Travel Agent

- `ChatOpenAI`와 `with_structured_output(Task)`를 Supervisor에 연결해 다음 Agent 선택을 Pydantic 객체로 받도록 작성했다.
- Planner는 같은 abstraction으로 `TripPlan`을 반환받되 UI에서 정한 출발지·목적지·날짜를 application code가 다시 보존했다.
- 실제 model response, token usage, API error, 비용 자료는 없으므로 structured request code와 호출 성공을 구분한다.

## 관련 개념

- [[summaries/2026-07-23-llm-openai-prompt-conversation|2026-07-23 LLM 입문과 OpenAI API·프롬프트·대화 맥락]]
- [[concepts/llm-prompt-engineering-patterns|LLM 프롬프트 엔지니어링 패턴]]
- [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]
- [[comparisons/openai-chat-completions-vs-responses-api|OpenAI Chat Completions vs Responses API]]
- [[entities/python|Python]]
- [[entities/langchain|LangChain]]
- [[concepts/youtube-caption-summary-keyword-pipeline|YouTube 자막 요약과 키워드 분석 파이프라인]]
- [[summaries/2026-08-04-travel-agent-supervisor-planner|2026-08-04 Travel Agent Supervisor와 Planner]]
- [[concepts/llm-agent-supervisor-routing|LLM Agent Supervisor와 작업 라우팅]]
- [[entities/langgraph|LangGraph]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/2026.07.23(목) - 시작.md`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/2026.07.24(금).md`
- `raw/KoreaICT/12. LLM/2026.07.31(금)/2026.07.31(금).md`
- `raw/KoreaICT/12. LLM/2026.08.04(화)/2026.08.04(화).md`
