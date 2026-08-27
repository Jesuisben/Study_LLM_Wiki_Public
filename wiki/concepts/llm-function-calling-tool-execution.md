---
title: LLM Function Calling과 tool 실행 루프
created: 2026-07-31
updated: 2026-07-31
type: concept
tags: [python]
sources:
  - raw/KoreaICT/12. LLM/2026.07.24(금)/2026.07.24(금).md
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724113934.png
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724121200.png
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724121507.png
status: growing
confidence: high
---

# LLM Function Calling과 tool 실행 루프

## 정의

Function Calling은 LLM이 자연어 요청에서 사용할 함수와 arguments를 구조화해 제안하고, application이 그 제안을 검증·실행한 뒤 결과를 다시 model에 보내 최종 답변을 만드는 pattern이다. LLM이 Python 함수나 DB를 스스로 실행하는 것이 아니라 **선택은 model, 실행과 권한은 application**이 맡는다.

## 왜 중요한가

일반 생성 답변은 상품 가격을 말할 수 있어도 실제 DB의 현재 값을 보장하지 않는다. tool loop는 자연어를 조회·추가 같은 application 작업으로 연결하면서 함수 schema, 실제 실행, 결과 message, 최종 표현을 분리한다. 이 구분은 이후 [[entities/langchain|LangChain]] tool·검색 integration을 이해하는 기준이 된다.

## 2026-07-24 수업의 구성요소

| 구성요소 | 책임 | 수업 구현 |
|---|---|---|
| 실제 함수 | DB 조회·변경 | `get_product_info`, `add_product` |
| tool schema | 함수 이름·설명·argument type·required를 model에 알림 | 두 JSON function 명세 |
| tool list | 이번 request에 허용할 함수 집합 | `tool_list` |
| 첫 model 호출 | 자연어를 답변 또는 tool call로 해석 | Chat Completions `tools=` |
| dispatcher | 함수 이름과 JSON arguments를 읽어 Python 함수 호출 | `if/elif` 분기 |
| tool message | 실제 함수 결과를 해당 call ID와 함께 history에 추가 | `role: tool` |
| 두 번째 model 호출 | 실행 결과를 사용자용 문장으로 변환 | 누적 messages 재호출 |

## 입력 → 처리 → 결과

### 조회 요청

“상품 1의 이름과 단가”는 name과 price를 각각 조회하는 두 tool call로 분해됐다. application은 두 DB 함수를 실행해 결과를 tool message로 넣고, model은 Keyboard와 30,000원을 한 문장으로 정리했다.

### 추가 요청

“HDD를 10만원에 10개 추가” 요청은 `add_product` arguments로 변환됐다. 함수는 parameterized insert와 commit을 수행하고 결과 문자열을 반환한다. DB Browser screenshot에는 기존 4행 뒤 5번 HDD·100,000·10이 보여 실제 insert artifact를 뒷받침한다.

## 완료 상태를 나누어 보기

1. 함수가 정의돼 있다.
2. tool schema가 함수와 맞는다.
3. tool list가 model request에 전달된다.
4. model이 tool call을 반환한다.
5. arguments가 parsing·검증된다.
6. application이 실제 함수를 실행한다.
7. DB/file/API 같은 외부 상태가 바뀌거나 조회된다.
8. 결과가 tool message로 model에 재전송된다.
9. 최종 assistant 답변이 표시된다.

07-24에는 조회·추가에 대해 embedded tool-call output과 최종 text가 있고, HDD 추가는 DB grid screenshot도 있다. 다만 모든 요청·오류 분기·재시도·현재 환경 재현을 증명하지 않는다.

## schema와 실제 함수의 정합성

schema의 name·required field·type은 Python 함수 signature와 일치해야 한다. model이 반환한 JSON은 신뢰할 수 없는 외부 입력처럼 다뤄야 한다.

수업 code의 `field`는 `name`, `price`, `stock` 설명을 주지만 실제 allowlist 검증 없이 SQL identifier로 보간된다. row 값은 parameter binding을 사용해도 column name은 별도 검증이 필요하다. 이는 수업 code에서 확인되는 경계이며 raw를 수정한 것은 아니다.

## 대화 history와 tool message

첫 assistant message에는 tool call이 들어 있고, 각 함수 결과는 `tool_call_id`와 함께 `role: tool`로 추가된다. 이 순서가 있어야 두 번째 model 호출이 “무슨 함수를 왜 호출했고 결과가 무엇인지” 연결할 수 있다. 자세한 저장·재주입 책임은 [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]가 맡는다.

## 오류·미완성 상태

- tool 이름이 예상 두 개가 아니면 `result`가 정해지지 않을 수 있다.
- JSON parsing, missing argument, DB 오류의 사용자용 처리 흐름이 없다.
- update 요청 예시는 주석에 있지만 update 함수·schema·dispatcher가 없다.
- 최종 두 번째 assistant message를 출력하는 문장이 제시된 code에서 보이지 않는다.
- DB 연결은 함수마다 열고 닫지만 예외 시 정리·rollback 흐름은 없다.
- tool schema를 전달했다고 model이 반드시 tool을 선택하거나 올바른 arguments를 준다는 보장은 없다.

## 관련 개념

- [[summaries/2026-07-24-streamlit-function-calling-sqlite|2026-07-24 Streamlit UI와 Function Calling·SQLite]]
- [[entities/openai-api|OpenAI API]]
- [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]
- [[concepts/langchain-lcel-output-parser|LangChain LCEL과 Output Parser]]
- [[entities/langchain|LangChain]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.24(금)/2026.07.24(금).md`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724113934.png`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724121200.png`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724121507.png`
