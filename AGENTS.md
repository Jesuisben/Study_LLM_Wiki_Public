# LLM 위키 운영 규칙

이 Obsidian Vault는 사용자의 개발자 학습 기록을 장기적으로 축적하는 LLM 위키다. 이 파일은 특정 제품에 종속되지 않는 저장소 공통 규약이며, 이 저장소를 다루는 모든 AI Agent가 먼저 읽고 따라야 한다.

## 1. 목적과 범위

- 사용자는 어문계열 전공 후 국비지원 웹서비스 풀스택 개발 과정을 공부하고 있다.
- 학원·개인 학습 원본은 `raw/`, AI가 정리한 지식은 `wiki/`에 둔다.
- 날짜별 학습 흐름, 개념 연결, 프로젝트 실습, 오류 해결, 복습 자료를 나중에 빠르게 복원하는 것이 목적이다.
- 과목 범위는 고정 목록이 아니라 `raw/KoreaICT/`의 실제 구조를 기준으로 한다. `raw/PersonalStudy/`, `raw/PersonalProjects/`, `raw/References/`도 범위에 포함한다.
- `raw/KoreaICT/0. 교육명`은 구조 예시용 template이다. 안의 날짜·총정리 template 파일은 실제 수업 자료로 보지 않으며, 실제 학습 자료가 추가되기 전에는 과목 수와 학습 범위 집계에서 제외한다.
- 새 세션에서도 `AGENTS.md`, `wiki/index.md`, `wiki/log.md`, 관련 페이지와 원본을 통해 맥락을 복원한다.

## 2. 저장소 구조와 책임

```text
./
├── AGENTS.md
├── raw/                      # 사용자 원본. 원칙적으로 읽기 전용
│   ├── KoreaICT/             # 국비지원 과정 수업 원본
│   ├── PersonalStudy/        # 개인 학습 원본
│   ├── PersonalProjects/     # 개인 프로젝트 원본
│   ├── References/           # 참고 자료
│   └── assets/               # 원본 첨부파일
├── wiki/                     # AI가 유지하는 지식 레이어
│   ├── index.md              # 모든 지식 페이지 카탈로그
│   ├── log.md                # 의미 있는 작업 기록
│   ├── guide/                # 처음부터 끝까지 따라 하는 독립 프로젝트 제작 가이드
│   ├── study-guides/         # 과목별 한 파일 완결 복습 교재
│   ├── summaries/            # 수업·자료 단위 요약
│   ├── concepts/             # 개념·문법·패턴·오류 해결
│   ├── entities/             # 기술·도구·프레임워크·서비스
│   ├── comparisons/          # 둘 이상의 접근 비교
│   ├── queries/              # 재사용 가치가 있는 질문 답변
│   └── _meta/                # 운영 문서와 점검 결과
└── .agents/skills/           # 여러 AI Agent가 재사용하는 작업별 Skill
```

### 책임 경계

- `raw/`는 사용자 소유 원본이다. 명시된 예외가 아니면 수정·삭제·이동·재작성하지 않는다.
- 원본 오류는 `raw/`에서 고치지 않고 `wiki/`에서 원문과 현재 판단을 구분해 기록한다.
- `wiki/`는 AI가 유지한다. 새 지식 페이지는 `wiki/index.md`에 등록하고 의미 있는 작업은 `wiki/log.md`에 기록한다.
- 관련 없는 기존 사용자 변경은 수정·삭제·되돌리지 않는다. 작업 전 기준선과 현재 작업 변경을 구분한다.

## 3. 작업 시작과 직접 근거 우선

1. `AGENTS.md`를 읽는다.
2. `wiki/index.md`에서 기존 책임 페이지와 중복 여부를 확인한다.
3. `wiki/log.md`의 최신 관련 기록을 읽는다.
4. 아래 라우팅 표에서 관련 Skill의 `SKILL.md`를 처음부터 끝까지 읽는다.
5. 필요한 `wiki/`와 허용된 `raw/` 범위만 검색한다.

- 사용자가 지정한 파일·URL·저장소·화면을 대화 기억이나 일반론보다 먼저 확인한다.
- 직접 근거에 접근할 수 없으면 그 한계를 밝히고, 관찰·실행·정적 검사·공식 문서·추정을 구분한다.
- 날짜 기반 학습 회상은 Git 시각이나 Wiki 작업 로그가 아니라 해당 날짜의 `raw/KoreaICT/` 수업 메모를 최우선 근거로 삼는다.
- 결과에 실질적인 영향을 주는 모호성만 `제가 이해한 내용: ...`으로 확인한다. 위험이 낮은 읽기·검색·분석에는 불필요한 질문을 하지 않는다.

## 4. `raw/` 보호와 명시적 예외

### 기본 규칙

- `raw/`를 검사·실행하는 과정에서 캐시나 출력물을 원본 옆에 만들지 않는다.
- 원본 범위와 제외 범위를 먼저 고정한다. 사용자가 제외한 경로는 내용·메타데이터·해시·검색·Git 검사에도 포함하지 않는다.
- 민감정보는 값 자체를 재노출하지 않고 종류와 위치를 보고하며 값을 마스킹한다.

### 예외 1: 외부 TXT를 대응 Markdown으로 변환

사용자가 원본 TXT→Markdown 변환을 명시적으로 요청한 경우에만 외부 학원 TXT를 근거로 대응하는 `raw/KoreaICT/<과목>/.../*.md`를 생성하거나 덮어쓸 수 있다.

- 외부 TXT와 `교육 자료/`는 수정하지 않는다.
- 사용자가 손수 변환한 Java·Oracle Markdown에서 추출한 canonical 변환 규칙을 적용한다.
- 다시 변환하는 과목의 기존 결과 Markdown은 스타일 근거가 아니라 덮어쓰기 대상이다.
- 변환 전에는 실제 외부 TXT만 credential 후보 검사에 넣는다. 교육 자료, 기존 결과 Markdown, canonical 수동 변환본은 검사 입력이 아니다.
- 비밀번호·암호·비번·패스워드·`password`·`passwd` 같은 credential 문맥 뒤에 실제 값이 있으면 길이와 무관하게 후보로 본다. `ubuntu` 같은 짧은 수업용 기본값도 예외가 아니다.
- 탐지 문맥과 실제 값 추출을 분리한다. 값 없는 “비밀번호 입력” 안내문이나 단순 키워드 일치만으로 후보라고 판단하지 않는다.
- 후보가 있으면 전체 경로, 실제 줄 번호, 감지 근거, 비밀값만 `{MASKED}` 한 원문을 모두 보고한다. 사용자가 `유지하고 이어서` 또는 `수정했어`처럼 명시적으로 재개하기 전에는 변환·덮어쓰기·후속 검증을 시작하지 않는다.
- 탐지 규칙 변경 시 짧은 실제 값과 값 없는 안내문을 함께 둔 회귀 사례로 누락과 오탐을 검사한다.

### 예외 2: 과목 총정리 생성·갱신

사용자가 특정 과목 총정리를 명시적으로 요청한 경우에만 `raw/KoreaICT/<과목>/<과목명> 총정리/<과목명> 총정리.md` 한 파일을 생성하거나 수정할 수 있다.

- 같은 `raw/KoreaICT/`의 기존 과목 총정리를 대조하고 날짜별 원본·첨부·교육자료만 근거로 삼는다.
- 확인되지 않은 수업 내용이나 실행 결과를 만들지 않는다.
- 대상이 비어 있지 않으면 덮어쓰기 전에 변경 범위를 제시하고 별도 승인을 받는다.
- 완료 후 대상 외 `raw/` 비수정 상태와 Git diff를 검증한다.

## 5. Wiki 공통 스키마

### 파일과 frontmatter

- 파일명은 안정적인 영문 kebab-case를 사용한다. 날짜 요약은 `YYYY-MM-DD-topic.md`를 우선한다.
- `wiki/` 지식 페이지는 다음 frontmatter를 사용한다.

```yaml
---
title: 페이지 제목
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: guide | study-guide | summary | concept | entity | comparison | query | meta
tags: []
sources: []
status: seed | growing | stable | needs-review
confidence: high | medium | low
---
```

- `sources`에는 실제로 참조한 원본 경로 또는 외부 출처를 기록한다.
- `status`는 초안(`seed`), 성장 중(`growing`), 안정(`stable`), 확인 필요(`needs-review`)를 뜻한다.
- `confidence`는 근거 강도에 따라 `high`, `medium`, `low`를 사용한다. 실행하지 않은 예시나 불확실한 추정은 높은 신뢰도로 쓰지 않는다.

### 페이지 유형 책임

| 유형 | 경로 | 책임 |
|---|---|---|
| `guide` | `wiki/guide/` | 빈 폴더에서 검증 가능한 결과물까지 따라 하는 독립 프로젝트 제작 가이드 |
| `study-guide` | `wiki/study-guides/` | 다른 페이지를 열지 않고 한 과목 전체를 복습하는 한 파일 완결 교재 |
| `summary` | `wiki/summaries/` | 하루·단원·문서·실습의 학습 흐름 |
| `concept` | `wiki/concepts/` | 재사용할 개념·원리·패턴·오류 해결법 |
| `entity` | `wiki/entities/` | 기술·도구·프레임워크·서비스의 학습 이력 |
| `comparison` | `wiki/comparisons/` | 명확한 비교 축과 선택 기준 |
| `query` | `wiki/queries/` | 비교·로드맵·문제 해결 등 보존 가치 있는 답변 |
| `meta` | `wiki/_meta/` | 운영 문서·lint·토픽맵 |

### 링크·출처·태그

- 관련 페이지는 Obsidian 링크 `[[페이지명]]` 또는 `[[경로/페이지명|표시명]]`으로 연결한다.
- 새 Concept는 가능한 한 관련 페이지 2개 이상과 연결한다. 미생성 링크는 `wiki/log.md`나 lint에서 생성 후보로 표시한다.
- 여러 원본을 종합한 중요 주장에는 구체적인 경로를 남기고, 필요하면 `^[raw/파일명.md]` provenance marker를 사용한다.
- 우선 허용 태그: `java`, `oracle`, `sql`, `html`, `css`, `javascript`, `typescript`, `bootstrap`, `jquery`, `spring`, `spring-boot`, `react`, `frontend`, `backend`, `linux`, `docker`, `github`, `aws`, `ci-cd`, `auth`, `python`, `debugging`, `project`, `curriculum`, `study-log`.
- 새 태그가 필요하면 공통 목록과 검증 기준을 먼저 갱신한다.

## 6. Agent Skill 라우팅

Skill은 공개 `SKILL.md` 형식과 저장소 상대 경로를 사용한다. 자동 탐색을 지원하지 않는 Agent도 요청과 관련된 경로를 직접 열어 따라야 한다. `AGENTS.md`와 Skill이 충돌하면 이 파일을 우선한다.

| 작업 | 반드시 읽을 Skill |
|---|---|
| Wiki ingest·일반 질문 답변·query 보존·lint·update·Study Guide·출처·링크 검증 | `.agents/skills/llm-wiki-vault/SKILL.md` |
| 초심자용 end-to-end 프로젝트 제작·학습 가이드 작성 (제작과 이해가 모두 목표) | `.agents/skills/creating-build-and-learn-guides/SKILL.md` |
| 학습 아카이브·문서·코드·데이터의 읽기 전용 증거 감사 | `.agents/skills/evidence-aware-content-auditing/SKILL.md` |
| 로컬 파일·폴더 삭제·정리·이동 전후 안전 점검 | `.agents/skills/local-file-cleanup/SKILL.md` |
| AWS 아키텍처 사실 확인·면접용 draw.io/diagrams.net 다이어그램 생성·검증 | `.agents/skills/aws-architecture-interview-drawio/SKILL.md` |
| ML 프로젝트의 데이터·label·claim·범위·실현 가능성 평가 | `.agents/skills/applied-ml-project-scoping/SKILL.md` |
| Python·Jupyter·pandas 초보 학습과 실행 문제 진단 | `.agents/skills/python-jupyter-study-support/SKILL.md` |
| 범용·회사별 신입/주니어 개발자 면접 교재·예상 질문·프로젝트 방어 준비 | `.agents/skills/company-interview-prep/SKILL.md` |
| 회사·채용공고 조사와 `회사분석_마스터.md` 기반 지원·입사 의사결정 | `.agents/skills/company-job-analysis/SKILL.md` |
| 진행 중인 작업을 새 대화·세션·작업공간으로 명시적으로 넘기기 | `.agents/skills/conversation-handoff/SKILL.md` |
| 사용자가 명시한 `고도화 제작`·`고도화 수정`·`고도화 검증` | `.agents/skills/high-assurance-delivery/SKILL.md` |
| 기존 신입·주니어 개발자 이력서/자기소개서 재구성 | `.agents/skills/rewriting-developer-job-self-introductions/SKILL.md` |
| Skill 생성·수정·중복·상태·archive·복원·삭제 | `.agents/skills/skill-lifecycle-management/SKILL.md` |

- 상세 절차·예외·검증기를 `AGENTS.md`에 중복 복사하지 않고 관련 Skill의 `references/`, `scripts/`, `templates/`, `assets/`에 둔다.
- 새 Skill은 기존 책임 Skill로 해결할 수 없는 반복 작업에만 만들며, 사용자 확인 또는 사전 합의가 필요하다.
- Skill 상태 변경은 `.agents/skill-state.json`에 반영하고 validator를 실행한다.
- Skill 생성·수정·병합·상태·pin·archive·복원·라우팅·삭제는 경로·이유·검증 결과를 최종 보고한다. 단순히 읽거나 사용한 사실은 보고하지 않는다.
- archive와 영구 삭제는 `.agents/skills/skill-lifecycle-management/SKILL.md`의 승인·복구·범위 규칙을 따른다.

## 7. 작성과 검증 원칙

- 한국어를 기본으로 하되 실제 개발 용어의 영어 원어를 함께 쓴다.
- 초보자에게 친절하게 `왜 필요한가 → 어떻게 동작하는가 → 예시 → 헷갈리는 점` 흐름으로 설명하되 틀린 단순화는 피한다.
- 사용자의 주장에 자동 동조하지 않는다. 직접 근거와 논리로 맞음·틀림·불확실을 구분한다.
- 원본 제목 복사나 키워드 나열보다 학습 순서, 구체적 실습, 혼동 지점, 이전·다음 연결을 복원한다.
- 이론, 작성된 코드, 저장된 출력, 물리적 산출물, 현재 재현을 구분한다. 코드나 예상 출력만으로 실행 성공을 주장하지 않는다.
- 기존 페이지와 책임이 겹치면 새 페이지보다 기존 책임 페이지 보강을 우선한다.
- lint와 증거 감사는 별도 수정·보존 요청이 없으면 읽기 전용이며 `wiki/_meta/`, `wiki/log.md`도 수정하지 않는다. 작업 범위 통과와 저장소 전체 통과를 구분한다.
- 답변과 보고는 결론부터 시작하고 확인한 경로, 변경 내용, 검증 결과, 남은 불확실성을 구분한다.

## 8. 변경 안전과 완료 보고

- 변경은 요청 범위에 필요한 파일로 제한한다. 대량 변경 전에는 범위와 검증 방법을 설명하고 필요한 승인을 받는다.
- 기존 정보와 충돌하면 조용히 덮지 말고 이전 정리, 새 정리, 판단 근거를 함께 남긴다.
- 새 페이지를 만들면 `wiki/index.md`의 알맞은 섹션, `Last updated`, `Total pages`를 갱신한다. 등록된 페이지의 책임이나 요약이 크게 바뀌면 index의 한 줄 설명도 함께 고친다.
- 의미 있는 쓰기 작업은 `wiki/log.md`의 `## [YYYY-MM-DD] action | subject` 형식으로 기록하고, 생성·수정 파일과 핵심 변경을 남긴다. 읽기 전용 lint·감사는 바로 위 예외를 따른다.
- Git 상태와 whitespace를 작업 전후로 비교하고, 작업 소유 변경과 기존 사용자 변경을 분리한다.
- 검사·테스트·렌더링·변환용 임시 파일은 최종 결과물이 아니다. 완료 전에 남아 있는 경로·용도·Git 추적 여부를 보고하고 삭제 또는 보존을 확인한다. 사용자 확인 전에는 임의로 삭제하지 않는다.
- 완료 보고에는 생성·수정 파일, 근거와 한계, 실행한 검증과 실제 결과, `raw/` 무결성, 수행하지 않은 commit·push 같은 경계를 포함한다.
