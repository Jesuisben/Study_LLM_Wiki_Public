---
title: OpenAI Chat Completions vs Responses API
created: 2026-07-31
updated: 2026-07-31
type: comparison
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/2026.07.23(목) - 시작.md
status: growing
confidence: high
---

# OpenAI Chat Completions vs Responses API

## 비교 목적

2026-07-23 수업에서 같은 “2022년 월드컵 우승팀” 질문을 [[entities/openai-api|OpenAI API]]의 두 request 형태로 호출했다. 이 페이지는 어느 방식이 절대적으로 우수하다고 정하는 대신, 수업 code에서 입력과 출력 구조를 어떻게 다르게 다뤘는지 구분한다.

## 한눈에 보기

| 항목 | Chat Completions | Responses API |
|---|---|---|
| 호출 형태 | `client.chat.completions.create(...)` | `client.responses.create(...)` |
| system 지시 | messages의 `role: system` | `instructions` |
| 사용자 입력 | messages의 `role: user` | `input` |
| assistant example/history | messages list에 role별 항목 추가 | 수업 few-shot에서는 `input` list에 role별 항목 추가 |
| 대표 text 접근 | 첫 choice의 message content | `response.output_text` |
| 원본의 model | `gpt-4o` | `gpt-5-nano` |
| 보존 output | ChatCompletion 객체·usage·답변 | Response 객체·completed 상태·답변 |
| 이날 활용 | 기본 Q&A·role·single/multi-turn | 간단 Q&A·zero/few-shot |

model이 서로 달라 두 output 차이를 API 형식 하나의 효과로 비교할 수는 없다. 이 표는 수업에서 작성한 구조와 사용 사례를 비교한다.

## Chat Completions의 입력 → 처리 → 결과

1. system과 user dictionary를 messages list에 담는다.
2. model·temperature·token 상한과 함께 요청한다.
3. response의 choices에서 첫 message content를 읽는다.
4. 필요하면 usage의 prompt·completion·total token을 확인한다.

월드컵 실습 output에는 아르헨티나 답변, `finish_reason='stop'`, prompt 30·completion 52·total 82 token이 보존됐다. single/multi-turn 실습은 같은 messages 구조를 새로 만들거나 누적해 문맥 차이를 만들었다.

## Responses API의 입력 → 처리 → 결과

1. system 성격을 `instructions`에 둔다.
2. 간단 요청은 문자열 `input`으로 전달한다.
3. role example이 필요하면 user/assistant 항목 list를 `input`으로 전달한다.
4. 최종 text는 `response.output_text`로 읽는다.

월드컵 실습 output에는 `status='completed'`인 message와 “아르헨티나다”라는 text가 보존됐다. few-shot 실습은 사전 정의 example을 input에 붙여 zero-shot보다 일정한 형식의 답을 얻었다.

## 응답 객체와 편의 접근자

Chat Completions 수업 code는 중첩된 choice→message→content를 직접 읽는다. Responses API 수업 code는 `output_text`를 최종 text의 편의 접근자로 설명한다. 원본의 “property decorator가 있어 변수처럼 사용한다”는 메모는 method라는 앞 표현과 충돌하므로, 이 위키에서는 **호출 괄호 없이 접근한 property 형태의 편의 속성**으로만 정리한다.

중첩 response 전체와 최종 text는 용도가 다르다.

- 전체 객체: status·model·usage·reasoning/output item 같은 metadata 확인
- 편의 text: 화면 표시나 다음 처리에 필요한 최종 문자열 접근

## 언제 무엇을 쓰는가

### 이날 수업 기준 Chat Completions가 자연스러운 경우

- system/user/assistant messages 배열을 직접 보고 대화 history를 학습할 때
- 기존 messages 기반 single/multi-turn code를 이어갈 때
- choices와 usage 구조를 직접 확인할 때

### 이날 수업 기준 Responses API가 자연스러운 경우

- `instructions`와 `input`으로 간단한 request를 구성할 때
- 최종 text를 `output_text`로 간결하게 읽을 때
- role example list를 input에 넣어 zero/few-shot을 비교할 때

이는 수업 code 기준의 선택 상황이다. 원본에 없는 최신 SDK 지원 범위·기능 우열·migration 정책은 추가하지 않는다.

## 공통점

- 둘 다 API key를 읽어 만든 같은 Python client에서 호출했다.
- model 이름과 생성 입력을 external OpenAI service에 보낸다.
- network·인증·model 처리 성공 뒤 response가 온다.
- API 형식과 별개로 prompt 품질, temperature, token 상한, history 구성, 사실 검증이 필요하다.
- response code가 존재한다는 사실과 실제 output이 보존됐다는 사실은 서로 다른 근거다. 이날은 두 방식 모두 해당 Q&A output이 있다.

## 헷갈리기 쉬운 포인트

- **API 차이 vs model 차이:** 수업은 `gpt-4o`와 `gpt-5-nano`를 각각 사용했으므로 답변 문구 차이를 endpoint 차이로 단정하지 않는다.
- **instructions vs system role:** 표현 위치가 다르지만 둘 다 model의 기본 행동 지시를 전달하는 데 사용됐다.
- **input list vs 자동 history:** role 항목을 list로 보낼 수 있다는 사실은 application이 이전 대화를 자동 저장한다는 뜻이 아니다.
- **output_text vs 전체 output:** 편의 text만 읽으면 metadata와 여러 output item을 놓칠 수 있다.
- **성공 범위:** 보존된 두 Q&A는 해당 request의 성공 근거이지 billing·모든 model·streaming·tools 성공 근거가 아니다.

## 관련 페이지

- [[summaries/2026-07-23-llm-openai-prompt-conversation|2026-07-23 LLM 입문과 OpenAI API·프롬프트·대화 맥락]]
- [[entities/openai-api|OpenAI API]]
- [[concepts/llm-prompt-engineering-patterns|LLM 프롬프트 엔지니어링 패턴]]
- [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]
- [[entities/python|Python]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/2026.07.23(목) - 시작.md`
