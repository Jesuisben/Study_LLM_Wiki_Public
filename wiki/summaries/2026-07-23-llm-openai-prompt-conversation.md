---
title: 2026-07-23 LLM 입문과 OpenAI API·프롬프트·대화 맥락
created: 2026-07-31
updated: 2026-07-31
type: summary
tags: [python, curriculum, study-log]
sources:
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/2026.07.23(목) - 시작.md
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723095011.png
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723095051.png
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723152407.png
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723154256.png
  - raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723154312.png
status: growing
confidence: high
---

# 2026-07-23 LLM 입문과 OpenAI API·프롬프트·대화 맥락

## 한 줄 요약

Python 프로젝트와 외부 `.env`를 준비한 뒤 OpenAI API의 요청·응답을 실제 text output으로 확인하고, temperature·role·few-shot·대화 history를 바꾸면 같은 model의 출력과 문맥 유지 방식이 어떻게 달라지는지 실습한 LLM 과목 첫날이다.

## 전체 수업 흐름

| 교시 | 입력 → 처리 → 결과 | 확인된 상태 |
|---|---|---|
| 1교시 | 제공 프로젝트 → `D:\PythonProject` 배치 → 외부 `myenv/.env` 준비 | 경로·절차 기록, 생성 결과 화면은 없음 |
| 2교시 | package 목록·API key 관리 → `python-dotenv`·utility 함수 → key 조회·masking | 예제 output과 실습 code 기록, 실제 secret은 원본에도 placeholder로 표기 |
| 3교시 | system/user message → `chat.completions.create()` → 답변·usage | 아르헨티나 답변과 prompt 30·completion 52·total 82 token output 보존 |
| 4교시 | 같은 창작 prompt + temperature 0/1/2 → 세 응답 비교 | 0과 1은 일관된 문장, 2는 다국어·기호가 섞인 붕괴 출력까지 보존 |
| 5교시 | instructions/input → `responses.create()` → `output_text` | 완료 상태의 Response와 한 문장 답변 output 보존 |
| 5~6교시 | system role·few-shot example → 같은 user 요청 → 형식·말투 변화 | 바리스타/한의사, zero-shot/few-shot 출력 보존 |
| 6교시 | 매 요청 새 messages vs 누적 messages → 후속 질문 | single-turn은 제주 문맥을 잃고 서울 일정을 답했으며 multi-turn은 제주 일정을 이어감 |
| 7교시 | system 지시·token 상한·temperature·history 절단 | 최적화 방법의 code와 설명만 있고 별도 비용 절감 측정값은 없음 |
| 8교시 | 기록 없음 | 학습 내용·결과 없음 |

수업은 [[entities/python|Python]]으로 API client와 message list를 조립하는 데서 출발했다. 이는 앞선 [[concepts/neural-network-training-basics|신경망 학습 기초]]의 `fit` 중심 학습과 달리, 이미 제공되는 대형 model에 입력을 보내 생성 결과를 받는 application 단계다. 후속 [[summaries/2026-07-24-streamlit-function-calling-sqlite|2026-07-24 수업]]은 이 기본 호출을 Streamlit UI와 Function Calling·SQLite 실행으로 확장했다. 이어 07-25에는 LangChain chain과 대화 memory, 07-27~28에는 vector RAG, 07-29~30에는 web search·crawler context로 발전했다.

## LLM과 수업 환경 준비

첨부 이론 그림은 LLM을 책·뉴스·웹 문서·코드·논문·대화 같은 대규모 언어 자료에서 pattern을 학습한 수학 model로 설명하고, 대표 예로 GPT·Gemini·LLaMA와 Q&A·글쓰기·번역·요약·code 생성·문서 분석을 제시한다. 이는 이론 도식이며 특정 model의 학습 corpus 규모나 성능 수치를 증명하지 않는다.

프로젝트는 `D:\PythonProject\llm_project`에 두고, `.env`는 프로젝트 밖 `D:\PythonProject\myenv`에 분리하도록 기록됐다. `OPENAI_API_KEY={OPENAI_API_KEY}`는 실제 key가 아니라 저장 형식의 placeholder다. 원본은 API key 생성 뒤 billing에서 최소 5달러를 입력하는 절차도 적지만, 결제 완료·잔액·실제 과금 내역은 보존하지 않는다.

package 표에는 OpenAI client, dotenv, Streamlit, LangChain 계열, FAISS, PDF reader, 검색·YouTube 도구가 열거돼 있다. `openai`, `python-dotenv`, `streamlit` 설치 지시와 version은 있지만 interpreter의 설치 완료 목록이나 실행 검증 output은 없다. 나머지는 후속 실습용 목록이므로 이날 사용 완료로 세지 않는다.

## API key를 code와 분리하기

`env_util.py`는 프로젝트 밖 `.env`를 `Path`로 지정하고 `load_dotenv(ENV_FILE_PATH)`로 process environment에 올린 뒤 다음 책임을 나눈다.

- `get_api_key`: 한 key 값을 반환하고 없으면 `None`
- `print_api_key`: 뒤쪽을 `*`로 masking해 일부만 표시
- `get_api_keys`: 여러 이름을 dictionary로 조회

기록된 output에는 `.env` 경로, `TEST_API_KEY` masking, 존재하지 않는 `MADONNA_KEY` 경고와 `None`이 있다. 이는 utility의 분기 동작을 보여 주지만 OpenAI secret 자체를 출력하거나 API 인증 성공을 증명하는 output은 아니다. 실제 OpenAI 호출 결과는 다음 실습에서 별도로 확인된다.

## OpenAI API 요청과 응답

[[entities/openai-api|OpenAI API]] 첫 실습은 `OpenAI(api_key=api_key)` client에 model·temperature·token 상한·messages를 전달했다. 질문은 “2022년 월드컵 우승팀”이고, 기록된 Chat Completions 응답은 아르헨티나를 답하며 `finish_reason='stop'`과 token usage를 포함한다.

같은 질문을 [[comparisons/openai-chat-completions-vs-responses-api|Chat Completions와 Responses API]] 두 방식으로 호출했다. Responses API에서는 system 성격을 `instructions`, 사용자 요청을 `input`에 두고, 중첩 output 대신 `response.output_text`로 최종 text를 읽었다. 두 output이 보존돼 있으므로 이날의 해당 요청 성공은 확인되지만, 모든 model·모든 후속 호출의 성공이나 현재 환경 재실행 성공으로 확대하지 않는다.

## 출력 성향과 프롬프트 설계

temperature 실습은 같은 가상 국가 요청을 0·1·2로 호출했다. 낮은 값의 두 결과는 수도와 국기를 문장으로 설명하지만 2의 결과는 여러 언어·기호가 섞이며 문장이 무너졌다. 이 한 실행은 높은 randomness가 불안정한 결과와 함께 나타날 수 있음을 보여 주지만, temperature별 정확도나 오류율을 통계적으로 측정한 실험은 아니다.

[[concepts/llm-prompt-engineering-patterns|LLM 프롬프트 엔지니어링 패턴]]에서는 다음 입력 요소를 분리했다.

- system/instructions: 역할·원칙·말투
- user/input: 실제 작업 요청
- assistant example/history: 이전 응답 또는 원하는 형식 예시
- context: 답변에 참고할 배경 자료
- constraints: 길이·형식·언어·금지 사항

바리스타와 한의사 role은 같은 피곤함 질문에 다른 말투와 추천을 만들었다. 사전 형식 few-shot은 연필·컵·의자 예시 뒤 “모자”를 같은 `단어: 정의` 형식으로 답하게 했다. 첨부 few-shot 그림은 이 구조의 설명 자료이며, 실제 한국어 output은 본문 text 기록이 근거다.

## single-turn과 multi-turn

[[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]] 실습의 차이는 model이 아니라 매 요청에 전달하는 `messages`다.

- single-turn은 매 loop마다 system과 현재 user message만 새로 만든다. 첫 질문의 제주도를 두 번째 요청에 보내지 않아, 후속 “2박 3일 일정”에 서울 예시를 답했다.
- multi-turn은 loop 밖 messages에 system을 두고 user와 assistant message를 차례로 append한다. 두 번째 호출에는 제주도 대화가 포함돼 제주 2박 3일 일정을 이어 답했다.

첨부 3-turn 대화 그림과 Chatbot 화면도 이전 발화를 다음 답변에서 사용하는 구조를 시각화한다. 다만 이미지 자체는 독립 API log가 아니며, 실제 terminal 대화 output과 구분한다.

## 출력 길이와 비용을 줄이는 작성 절차

원본은 답변 길이 지시, `max_tokens`, 낮은 temperature, 최근 6개 message만 유지하는 history 절단을 제시한다. 이 중 system 지시는 내용상 제한이고 token parameter는 물리적 출력 상한이다. history 절단은 입력 context를 줄일 수 있지만 오래된 정보 손실이라는 대가가 있다.

별도 전후 token·비용 측정 output은 없다. 따라서 “절감 방법을 작성했다”까지 확인되며, 몇 token 또는 얼마의 비용을 줄였다는 수치는 만들지 않는다.

## 헷갈리기 쉬운 점

- LLM은 학습된 model이고 OpenAI API는 그 model에 network 요청을 보내는 interface다.
- model을 “학습했다”는 이론과 이날 사용자가 model을 fine-tuning했다는 뜻은 다르다. 이날은 API inference 호출이다.
- `.env`를 프로젝트 밖에 두는 것은 실수 방지층이지 secret 관리의 완전한 보장을 뜻하지 않는다. 출력·log·공유·환경 접근도 따로 통제해야 한다.
- temperature는 다양성 조절값이지 사실성을 보장하는 점수가 아니다.
- assistant message는 이전 응답을 표현하지만, client가 다음 request에 다시 보내지 않으면 model이 자동 기억하지 않는다.
- output text가 있다는 것은 해당 호출 결과가 보존됐다는 뜻이다. package 설치 전체, billing, 모든 external model 호출, 현재 재현 성공까지 증명하지 않는다.

## 이전·다음 연결

- Python 실행 기반: [[entities/python|Python]], [[concepts/python-functions-modules-packages|Python 함수, 모듈, 패키지]]
- Machine Learning 선행: [[concepts/text-representation-bow-tfidf-word2vec|BoW·TF-IDF·Word2Vec 텍스트 표현]], [[concepts/neural-network-training-basics|신경망 학습 기초]], [[concepts/machine-learning-model-lifecycle|Machine Learning 모델 생명주기]]
- 당일 핵심: [[entities/openai-api|OpenAI API]], [[concepts/llm-prompt-engineering-patterns|LLM 프롬프트 엔지니어링 패턴]], [[concepts/llm-conversation-history-context|LLM 대화 history와 문맥 유지]], [[comparisons/openai-chat-completions-vs-responses-api|OpenAI Chat Completions vs Responses API]]
- 후속: [[summaries/2026-07-24-streamlit-function-calling-sqlite|2026-07-24 Streamlit UI와 Function Calling·SQLite]] → [[summaries/2026-07-25-langchain-lcel-structured-output-chat-memory|2026-07-25 LangChain LCEL·구조화 출력·대화 메모리]] → [[summaries/2026-07-27-rag-embedding-faiss-cafe-chatbot|2026-07-27 RAG·Embedding·FAISS 카페 챗봇]] → [[summaries/2026-07-28-pdf-chroma-rag-chat-history|2026-07-28 PDF·Chroma RAG와 대화 history]] → [[summaries/2026-07-29-duckduckgo-webbaseloader-search-preparation|2026-07-29 DuckDuckGo·WebBaseLoader 검색 파이프라인 준비]] → [[summaries/2026-07-30-llm-web-search-youtube-pipeline|2026-07-30 웹 검색 RAG와 YouTube 자막 수집]]

## 출처

- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/2026.07.23(목) - 시작.md`
- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723095011.png`
- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723095051.png`
- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723152407.png`
- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723154256.png`
- `raw/KoreaICT/12. LLM/2026.07.23(목) - 시작/첨부파일/Pasted image 20260723154312.png`
