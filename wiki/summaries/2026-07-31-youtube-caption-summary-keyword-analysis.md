---
title: 2026-07-31 YouTube 자막 요약과 키워드 분석
created: 2026-08-03
updated: 2026-08-05
type: summary
tags: [python, curriculum, study-log]
sources:
  - raw/KoreaICT/12. LLM/2026.07.31(금)/2026.07.31(금).md
status: growing
confidence: high
---

# 2026-07-31 YouTube 자막 요약과 키워드 분석

## 한 줄 요약

전날 만든 YouTube 검색·자막 저장 골격에 LangChain 기반 영상별 요약, KoNLPy 키워드 빈도 분석, matplotlib 막대그래프, Streamlit 결과 화면을 연결해 전체 파이프라인의 코드를 완성한 날이다.

[[summaries/2026-07-30-llm-web-search-youtube-pipeline|07-30]]에는 검색 metadata·자막 Document·영상 카드까지만 작성되고 요약·키워드 모듈이 비어 있었다. 이날은 비어 있던 모듈을 채워 `검색 → 자막 → chunk → LLM 요약 → 명사 빈도 → 화면 표시` 흐름으로 확장했다.

## 전체 교시와 학습 흐름

| 교시 | 학습 내용 | 증거와 완료 경계 |
|---|---|---|
| 1~4교시 | `youtube` 패키지의 keyword·LLM·UI·main·검색·영상 표시 모듈 작성 | Python code 6개가 기록됐고 AST 문법 검사를 통과함 |
| 5교시 | `chapter04_vision` 패키지와 하위 파일 복사 | 세부 파일·code·실행 결과가 없어 내용 확정 불가 |
| 6~7교시 | 자습 | 별도 학습 내용 없음 |
| 8교시 | 멘토링 일정 안내 | 기술 학습 내용과 분리 |

대상 날짜 폴더에는 Markdown 1개만 있고 별도 첨부·caption text·화면 screenshot·graph artifact는 없다. 따라서 아래 내용은 **코드 구성과 의도한 데이터 흐름**을 설명하며 외부 검색·자막 다운로드·OpenAI 호출·그래프 렌더링의 실제 성공으로 확대하지 않는다.

## YouTube 요약 애플리케이션 구조

### 모듈별 책임

| 파일 | 책임 |
|---|---|
| `youtube_streamlit.py` | 검색부터 요약·키워드 표시까지 전체 순서 조정 |
| `youtube_util.py` | YouTube 검색, URL 정규화, 자막 Document 로드·text 저장 |
| `llm_util.py` | ChatOpenAI model, 요약 prompt·chain, chunk 분할과 영상별 요약 |
| `keyword_util.py` | 전체 자막에서 Okt 명사 추출, 불용어·길이 filtering, 빈도 계산·막대그래프 |
| `video_util.py` | 영상 metadata·요약·키워드 순위와 graph를 Streamlit에 표시 |
| `ui_util.py` | page·sidebar·spinner 이후 상태 message 구성 |
| `stopword.txt` | 키워드 집계에서 제외할 단어 목록 |

이 분리는 [[concepts/youtube-caption-summary-keyword-pipeline|YouTube 자막 요약과 키워드 분석 파이프라인]]의 각 단계를 함수·모듈 단위로 나눠 실패 지점을 추적하려는 구조다.

## 입력 → 처리 → 결과

1. 사용자가 Streamlit sidebar에서 검색어와 영상 개수를 고르고 검색 버튼을 누른다.
2. `YoutubeSearch` 결과에 full URL과 후속 `content`, `summary` 필드를 추가한다.
3. `YoutubeLoader`로 한국어·영어 자막을 LangChain `Document` 목록으로 읽고 `captions/`에 문자열로 저장한다.
4. `RecursiveCharacterTextSplitter`가 자막 Document를 3,000자 chunk와 300자 overlap으로 나눈다.
5. `create_stuff_documents_chain`이 chunk를 system prompt의 `{context}`에 넣어 영상별 Markdown 요약을 요청한다.
6. 모든 영상의 자막 `page_content`를 합치고 Okt `nouns()`로 명사를 추출한다.
7. 길이 2자 이상·불용어 제외 조건을 적용한 뒤 `Counter.most_common(10)`으로 상위 키워드를 계산한다.
8. Streamlit은 영상별 요약 expander, 키워드 순위, matplotlib 막대그래프를 표시하도록 작성됐다.

## 핵심 개념

### Document와 chunk

자막 loader의 반환값은 단순 문자열이 아니라 LangChain `Document` 목록이다. 요약 단계에서는 이 문서를 chunk로 나눈 뒤 chain의 context로 전달한다. 자막 저장 단계의 `str(video['content'])`는 Document 표현 전체를 text로 쓰므로, 순수 자막만 저장하는 형식과는 다르다.

### 요약과 키워드 분석은 다른 출력

- LLM 요약은 prompt에 따라 핵심 주제·분위기·주요 키워드·인물·쟁점을 생성한다.
- 빈도 분석은 LLM 요약문이 아니라 각 영상의 원본 자막 `page_content`를 합쳐 Okt와 Counter로 계산한다.

main이 `summary_videos`를 키워드 함수에 넘기지만 그 객체 안의 `content`를 읽기 때문에, 변수명만 보고 “LLM 요약문을 형태소 분석한다”고 해석하면 안 된다.

### 기존 학습과의 연결

- [[entities/langchain|LangChain]]: Document loader, text splitter, prompt, ChatOpenAI, document chain
- [[entities/streamlit|Streamlit]]: 검색 조건, 진행 상태, 영상·요약·키워드 결과 화면
- [[concepts/korean-text-mining-pipeline|한국어 텍스트 마이닝 파이프라인]]: Okt 명사 추출, 불용어 제거, 빈도 계산
- [[entities/konlpy|KoNLPy]]: 자막에서 명사 token 추출
- [[entities/matplotlib|matplotlib]]: 상위 키워드 막대그래프 Figure 생성
- [[entities/openai-api|OpenAI API]]: ChatOpenAI가 감싸는 외부 model 호출 계층

## 코드상 주의점

- `create_model()`은 전달받은 API key를 그대로 `print()`하도록 작성돼 있다. 실제 값을 log에 출력하면 secret 노출 위험이 있으므로 주석 처리된 main의 출력뿐 아니라 utility 내부 출력도 제거 대상이다.
- 자막 저장은 `Document` 목록의 문자열 표현을 그대로 기록한다. 재사용하려면 metadata와 순수 text의 저장 형식을 분리하는 편이 낫다.
- 자막이 없는 영상은 요약을 건너뛰지만 검색 결과·요약·키워드의 성공 건수를 별도로 집계하지 않는다.
- keyword 분석은 모든 영상의 자막을 하나로 합치므로 영상별 차이보다 전체 빈도가 강조된다.
- `draw_keyword_header()`는 divider만 그리고 실제 header text는 추가하지 않는다.
- 외부 검색·YouTube 자막·OpenAI 호출을 한 button 흐름에서 순차 실행하므로 network 오류·rate limit·긴 처리 시간을 단계별로 관찰해야 한다.

## 실행·artifact 경계

- 원본의 Python fence 6개는 AST parse 6/6을 통과했다.
- API key·password·private key의 실제 literal 값 후보는 발견되지 않았다.
- package 설치 output, YouTube 검색 결과, 자막 loader output, caption text file, LLM response, keyword count, Streamlit browser 화면, matplotlib image는 날짜 폴더에 없다.
- 따라서 “전체 pipeline code가 작성됐다”는 말은 가능하지만 “YouTube 요약 앱이 실제로 정상 실행됐다”는 결론은 낼 수 없다.

## 헷갈린 점 / 질문

- 검색 metadata가 있어도 해당 영상에 요청 언어의 자막이 있다는 뜻은 아니다.
- Python AST 통과는 import package·network·credential·model 호출 성공을 증명하지 않는다.
- LLM이 prompt에 적힌 `주요 키워드`를 생성하는 것과 Okt·Counter가 실제 자막 빈도를 계산하는 것은 서로 다른 분석이다.
- `Figure` 객체가 생성되도록 작성됐다는 사실과 Streamlit에서 정상 렌더링되거나 파일로 저장됐다는 사실은 다르다.
- 5교시의 vision 패키지는 세부 내용이 없어 이날의 확인된 YouTube 파이프라인과 합치지 않는다.

## 이전·다음 연결

- 이전: [[summaries/2026-07-30-llm-web-search-youtube-pipeline|2026-07-30 웹 검색 RAG와 YouTube 자막 수집]]
- 당일 핵심: [[concepts/youtube-caption-summary-keyword-pipeline|YouTube 자막 요약과 키워드 분석 파이프라인]]
- 선행 기술: [[concepts/search-crawl-context-llm-pipeline|검색·크롤링·컨텍스트 기반 LLM 답변 파이프라인]], [[concepts/korean-text-mining-pipeline|한국어 텍스트 마이닝 파이프라인]]
- 다음 수업: [[summaries/2026-08-03-langgraph-stategraph-conditional-routing|2026-08-03 LangGraph StateGraph와 조건부 라우팅]]에서 순차 pipeline을 공유 State·조건부 분기 graph로 확장한다.
- 후속 확인: 실제 검색·caption artifact·LLM response·키워드 graph와 단계별 오류 처리가 필요하다.

## 출처

- `raw/KoreaICT/12. LLM/2026.07.31(금)/2026.07.31(금).md`
- 대상 날짜 폴더에는 별도 첨부파일이 없다.
