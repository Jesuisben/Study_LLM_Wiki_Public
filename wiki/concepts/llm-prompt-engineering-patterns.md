---
title: LLM 프롬프트 엔지니어링 패턴
created: 2026-07-31
updated: 2026-07-31
type: concept
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/2026.07.23(목) - 시작.md
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723152407.png
  - raw/KoreaICT/12. LLM/2026.07.25(토)/2026.07.25(토).md
status: growing
confidence: high
---

# LLM 프롬프트 엔지니어링 패턴

## 정의

프롬프트 엔지니어링(prompt engineering)은 LLM에 전달할 역할·작업·배경·예시·출력 제한을 설계해 원하는 응답의 방향과 형식을 더 명확하게 만드는 작업이다. 2026-07-23 수업은 role prompt와 zero/few-shot 비교를 실제 [[entities/openai-api|OpenAI API]] 응답으로 확인했다.

## 왜 중요한가

“리눅스 설명해줘”처럼 범위가 넓은 요청은 대상 독자·범위·길이·형식이 비어 있다. 수업은 “신입 개발자에게 파일 시스템을 5문장 이내로 예시와 함께”처럼 조건을 더해 결과를 통제하는 방향을 배웠다. 다만 명확한 prompt도 외부 사실 검증이나 model 정확도를 자동 보장하지는 않는다.

## 입력 요소의 책임

| 요소 | 하는 일 | 수업 예 |
|---|---|---|
| system/instructions | model의 역할·행동 원칙·말투 설정 | 바리스타, 한의사, 친절한 tutor |
| user/input | 실제로 처리할 질문·작업 | 피곤할 때 마실 것, “모자” 정의 |
| assistant | 이전 응답이나 원하는 답안 형식 제시 | `연필: ...`, `컵: ...`, `의자: ...` |
| context | 답변에 참고할 문서·배경 | 이날은 구성 요소로 소개, 후속 07-30에 기사 본문 사용 |
| constraints | 길이·형식·언어·금지 사항 제한 | 2~3문장, 7문장 이내, 객관적 정의만 |

system은 사용자 질문을 대신하지 않고, context는 형식 지시를 대신하지 않는다. 서로 다른 책임을 한 prompt request 안에서 조합한다.

## role prompting

같은 “오늘 좀 피곤한데 뭐 마시면 좋을까?”라는 user message에 system role만 바꿨다.

- 바리스타 role은 에스프레소·아메리카노·라떼처럼 커피 메뉴를 친절한 추천 말투로 답했다.
- 한의사 role은 대추차·국화차·생강차와 휴식을 차분한 조언 형식으로 답했다.

이 output은 role 지시가 표현과 관점을 바꾼 사례다. 추천의 의학적 효과를 검증한 자료나 개인 건강 진단 결과는 아니므로 사실 근거로 재사용하지 않는다.

## zero-shot과 few-shot

- **zero-shot:** 원하는 작업과 규칙만 주고 example 없이 답을 요청한다.
- **one-shot:** example 한 개로 형식을 보여 준다.
- **few-shot:** 여러 user/assistant example을 제공한 뒤 새 입력을 같은 pattern으로 처리하게 한다.

수업에서는 system에 “사전처럼 간단하고 객관적인 정의만 제시”를 넣고, 연필·컵·의자 세 쌍을 example로 제공했다. zero-shot의 “모자” 답은 번호와 설명으로 나왔지만, few-shot 답은 `모자: ...` 형식을 따랐다. 이는 few-shot이 **예시에 반복된 출력 pattern**을 전달한 사례다.

첨부 그림도 Pencil·Cup·Chair의 dictionary style example 뒤 Hat을 같은 형식으로 생성하는 구조를 보여 준다. 그림은 개념 설명 자료이고, 한국어 zero/few-shot text는 별도 기록된 API output이다.

## temperature와 prompt를 구분하기

prompt는 무엇을 어떻게 답할지 지시하고 temperature는 생성 시 token 선택의 randomness 경향을 조절한다. 이날 같은 아틀란티스 요청에서 0·1·2를 비교했으며, 2에서 다국어·기호가 섞인 붕괴 output이 보존됐다.

- 낮은 temperature가 prompt를 더 명확하게 만드는 것은 아니다.
- 높은 temperature가 창의성을 항상 향상시키는 것도 아니다.
- 한 번의 출력으로 temperature별 오류율이나 품질 순위를 확정할 수 없다.

## 2026-07-25 Prompt Template 확장

[[summaries/2026-07-25-langchain-lcel-structured-output-chat-memory|07-25]]에는 role·question의 바뀌는 부분을 `ChatPromptTemplate` variable로 분리하고, 같은 prompt를 string·JSON·structured output chain에 재사용했다. prompt의 역할·질문 설계와 parser의 출력 변환은 별도 책임이며, 자세한 chain 구조는 [[concepts/langchain-lcel-output-parser|LangChain LCEL과 Output Parser]]가 맡는다.

## 출력 제한

수업은 두 제한을 함께 쓰는 방법을 권했다.

1. system message에 “2~3문장 이내”처럼 의미상 길이 제한을 둔다.
2. `max_tokens` 또는 API별 output token 상한으로 물리적 최대 길이를 둔다.

첫 방법은 model이 따르도록 요청하는 instruction이고, 둘째는 생성 가능한 token 수의 상한이다. 낮은 temperature나 오래된 history 절단도 token 사용에 영향을 줄 수 있지만, 이날 전후 비용 측정값은 없다.

## 완료 조건과 위험

| 단계 | 확인할 것 | 과확정하면 안 되는 것 |
|---|---|---|
| prompt 작성 | 역할·작업·example·제약 존재 | 좋은 답변 보장 |
| API request | model과 입력이 올바르게 전달됨 | 모든 호출 성공 |
| output | 실제 text·finish 상태 보존 | 사실 정확성·재현성 보장 |
| 비교 | 같은 입력에서 바꾼 변수가 명확함 | 한두 응답으로 통계적 결론 |
| 운영 | token·비용·안전·secret 관리 | prompt만으로 전체 안전 확보 |

## 자주 헷갈리는 점

- assistant example은 “정답 DB”가 아니라 request에 포함한 pattern이다.
- few-shot example이 많아질수록 입력 token과 오래된 예시의 충돌 가능성도 늘어난다.
- role은 권위 있는 사실 출처가 아니다. 한의사 role을 줬다고 의료 검증이 생기지 않는다.
- prompt의 context와 [[concepts/search-crawl-context-llm-pipeline|검색·크롤링 context]]는 연결되지만, context를 제공했다고 citation과 사실 검증이 자동 완성되지는 않는다.
- 대화 history는 prompt의 한 입력 구성 요소이며 자세한 상태 관리는 [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]가 맡는다.

## 관련 개념

- [[summaries/2026-07-23-llm-openai-prompt-conversation|2026-07-23 LLM 입문과 OpenAI API·프롬프트·대화 맥락]]
- [[entities/openai-api|OpenAI API]]
- [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]
- [[comparisons/openai-chat-completions-vs-responses-api|OpenAI Chat Completions vs Responses API]]
- [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/2026.07.23(목) - 시작.md`
- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723152407.png`
- `raw/KoreaICT/12. LLM/2026.07.25(토)/2026.07.25(토).md`
