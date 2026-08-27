---
title: 2026-07-24 Streamlit UI와 Function Calling·SQLite
created: 2026-07-31
updated: 2026-07-31
type: summary
tags: [python, curriculum, study-log]
sources:
  - raw/KoreaICT/12. LLM/2026.07.24(금)/2026.07.24(금).md
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724094020.png
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724094942.png
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724095242.png
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724103016.png
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724103327.png
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724111519.png
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724113934.png
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724114151.png
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724114230.png
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724121200.png
  - raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724121507.png
status: growing
confidence: high
---

# 2026-07-24 Streamlit UI와 Function Calling·SQLite

## 한 줄 요약

전날의 console 기반 OpenAI 호출을 [[entities/streamlit|Streamlit]] 웹 UI로 옮긴 뒤, 자연어 요청을 LLM의 tool 선택과 Python 함수·SQLite 실행으로 연결하는 [[concepts/llm-function-calling-tool-execution|Function Calling 실행 루프]]를 작성하고 화면·DB artifact로 일부 결과를 확인한 날이다.

## 이전 날짜에서 이어받은 것

[[summaries/2026-07-23-llm-openai-prompt-conversation|07-23]]에는 API client, role, prompt, message history가 중심이었다. 이날은 같은 Python·OpenAI 기반에 두 책임을 더했다. 첫째는 입력과 결과를 웹 화면에 배치하는 UI, 둘째는 model이 답을 직접 꾸미는 데서 멈추지 않고 application 함수를 선택하도록 하는 tool orchestration이다.

## 전체 수업 순서

| 구간 | 입력 → 처리 → 결과 | 근거 수준 |
|---|---|---|
| 1교시 전반 | Streamlit 실행 명령·widget 이론 → 첫 페이지·입력 widget 작성 → browser 화면 | 명령·code와 실제 UI screenshot 존재 |
| 1교시 후반 | 가전제품 DataFrame → `st.dataframe`·bar/line chart → 표와 graph 화면 | code와 screenshot 존재 |
| 2교시 | template·배포 개요, SQLite Browser 설치 안내 | 설명·설치 절차이며 설치 log는 없음 |
| 3교시 | 상품 sample → SQLite table 생성·초기화 → `database.db` | code, DB Browser의 4행 물리 화면 존재 |
| 4~6교시 | 자연어 → OpenAI tool call → Python DB 함수 → tool 결과 재전송 → 최종 답변 | code, text output, HDD 추가 뒤 5행 DB 화면 존재 |
| 7~8교시 | 기록 없음 | 결과 없음 |

## Streamlit 입력·처리·표시

`streamlit_widget_new.py`는 page config 뒤 이름·나이·주 사용 언어를 받고, 버튼을 누른 실행에서 success box와 입력값을 표시한다. 첨부 화면은 `Hello Streamlit~`, 입력 widget, 결과 영역이 browser에 렌더링된 상태를 보여 준다. 가전제품 예제는 냉장고·세탁기·TV·전자레인지·에어컨의 판매량 DataFrame을 표, 막대그래프, 꺾은선그래프로 표시한다.

따라서 Streamlit server와 두 페이지의 browser rendering은 screenshot 범위에서 확인된다. 반면 package 설치 명령, 외부 address 접속, domain·cloud·reverse proxy 배포는 안내만 있고 실제 완료 결과는 없다.

## SQLite 데이터 준비

`db_init_new.py`의 책임은 다음과 같다.

1. `database.db`에 연결한다.
2. `products(product_id, name, price, stock)`를 만든다.
3. 재실습을 위해 기존 행을 지운다.
4. 네 상품을 parameterized `executemany`로 넣고 commit한다.
5. 연결을 닫고 완료 문구를 출력하도록 작성한다.

DB Browser screenshot에는 `products`의 4행이 실제로 보인다. Keyboard 30,000/15, Mouse 15,000/40, Monitor 200,000/7, USB Cable 5,000/100이 code의 seed와 대응한다. 이는 table·seed가 존재한 물리 artifact 화면이지만, 날짜 폴더에 `database.db` 원본 파일 자체가 보존된 것은 아니다.

## Function Calling 실행 루프

`db_functions_new.py`는 실제 DB 함수와 model에 전달할 JSON tool schema를 함께 둔다. `get_product_info`는 상품 번호와 조회 field를 받아 parameterized row 조건으로 값을 읽고, `add_product`는 이름·가격·재고를 insert·commit한다. `db_main_new.py`는 다음 순서를 조정한다.

1. user message를 history에 추가한다.
2. tool 목록과 함께 Chat Completions를 호출한다.
3. 반환된 tool call의 JSON arguments를 parsing한다.
4. 함수 이름에 따라 Python 함수를 실행한다.
5. 결과를 `role: tool` message로 추가한다.
6. model을 다시 호출해 사용자가 읽을 최종 문장을 만든다.

본문 text에는 상품 1의 이름·단가를 각각 조회한 두 tool call과 HDD 추가 tool call, 최종 자연어 답변이 보존돼 있다. 별도 DB grid screenshot에는 5번 `Hard Disk Drive (HDD)`가 100,000원·재고 10개로 추가된 상태가 보인다. 따라서 HDD insert는 화면 artifact까지 확인되지만, 모든 예시 요청이나 update 기능 전체가 구현·검증됐다고 확대하지 않는다.

## 코드·출력·artifact 경계와 불일치

- `streamlit run`·package 설치·외부 접속은 절차이고, 두 browser screenshot만 화면 실행 근거다.
- `database.db` 생성 code와 DB Browser 화면은 대응하지만 실제 DB 파일은 대상 날짜 폴더에 없다.
- 본문의 두 tool call·최종 답변은 embedded output이고, HDD 5행 grid는 그 insert 결과를 뒷받침하는 screenshot이다.
- `db_main_new.py`는 최종 두 번째 `ai_message`를 화면에 출력하는 문장이 보이지 않는다. 따라서 기록된 최종 `AI : ...` 문구가 제시된 code 그대로 출력됐다고 단정하지 않는다.
- schema는 조회·추가 두 함수만 제공한다. 주석의 “상품 3 재고를 50으로 변경” 요청에 대응하는 update tool은 없다.
- `get_product_info`의 field가 SQL identifier로 문자열 보간된다. model schema의 설명은 `name`, `price`, `stock`을 제시하지만 runtime allowlist 검증은 없다.

## 첨부 artifact 판정

11개 PNG는 Streamlit 소개·widget/UI·Function Calling 설명도, 실제 Streamlit 화면, DB Browser 화면으로 나뉜다. 특히 12:12 screenshot은 seed 4행, 12:15 screenshot은 HDD가 추가된 5행을 보여 준다. 나머지 설명 그림은 개념 이해를 돕지만 독립 API log가 아니다.

## 다음 날짜로 이어진 것

[[summaries/2026-07-25-langchain-lcel-structured-output-chat-memory|07-25]]에는 직접 client/tool dispatch에서 [[entities/langchain|LangChain]]의 prompt→model→parser chain, structured output, message-history wrapper로 추상화가 이동한다. Streamlit은 이후 07-25 카페 chat, 07-27~28 vector RAG, 07-29~30 검색 application의 공통 UI가 된다.

## 관련 페이지

- [[entities/openai-api|OpenAI API]]
- [[entities/streamlit|Streamlit]]
- [[concepts/llm-function-calling-tool-execution|LLM Function Calling과 tool 실행 루프]]
- [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]]
- [[concepts/langchain-lcel-output-parser|LangChain LCEL과 Output Parser]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.24(금)/2026.07.24(금).md`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724094020.png`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724094942.png`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724095242.png`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724103016.png`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724103327.png`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724111519.png`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724113934.png`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724114151.png`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724114230.png`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724121200.png`
- `raw/KoreaICT/12. LLM/2026.07.24(금)/첨부파일/Pasted image 20260724121507.png`
