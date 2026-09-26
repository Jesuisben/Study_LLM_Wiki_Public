# Study LLM Wiki

> 개발 교육과 개인 학습 과정에서 얻은 지식을 **원본 기록 → 구조화된 Wiki → 재사용 가능한 AI Skill**로 발전시키기 위해 구축한 개인 Knowledge Base입니다.

단순히 수업 내용을 저장하는 데 그치지 않고, 다시 찾고 복습하고 재사용할 수 있도록 지식을 구조화하는 것을 목표로 합니다.  
Obsidian을 기반으로 학습 원본과 정리된 지식 레이어를 분리하고, `AGENTS.md`와 repository-local Skills를 통해 다양한 AI Agent와 일관된 방식으로 협업할 수 있도록 운영 규칙을 구성했습니다.

---

## 왜 만들었나요?

개발을 공부하면서 수업 내용, 실습 코드, 오류 해결 과정, 프로젝트 경험이 빠르게 쌓였습니다.

처음에는 날짜별로 학습 내용을 기록하는 방식으로 시작했지만, 시간이 지나면서 다음과 같은 문제가 생겼습니다.

- 예전에 배운 내용을 다시 찾기 어려움
- 같은 개념을 여러 번 다시 조사하게 됨
- 프로젝트에서 해결했던 문제와 학습 내용이 서로 연결되지 않음
- AI에게 질문할 때마다 저장소 구조와 작업 방식을 다시 설명해야 함
- 어렵게 해결한 문제 해결 과정을 다음 작업에서 재사용하기 어려움

이 문제를 줄이기 위해 학습 원본은 그대로 보존하면서, AI와 함께 내용을 요약·연결·분류하여 장기적으로 활용할 수 있는 Wiki 구조로 발전시켰습니다.

---

## Knowledge Flow

```text
학습 / 실습 / 프로젝트
        │
        ▼
      raw/
원본 학습 기록과 참고 자료
        │
        ▼
      wiki/
요약 · 개념 · 비교 · 가이드 · 질의 형태로 구조화
        │
        ▼
.agents/skills/
반복 가능하고 재사용 가치가 있는 문제 해결 절차를 Skill로 축적
```

`raw/`와 `wiki/`의 역할을 분리한 것이 이 저장소의 핵심입니다.

원본을 직접 수정해 과거 학습 기록을 덮어쓰는 대신, 원본은 근거로 남겨두고 새롭게 정리하거나 수정한 판단은 `wiki/`에 별도로 축적합니다.

`raw/KoreaICT/`는 교육 과정의 학습 내용을 과목별로 구분하고, 각 과목 안에서는 날짜별 폴더에 그날 배운 내용과 실습 과정, 복습을 위한 정리·메모를 기록합니다. 필요에 따라 교육 자료를 별도 폴더로 관리하고, 과목 학습 내용을 다시 정리한 총정리 자료도 함께 보관합니다.

---

## Repository Structure

```text
Study_LLM_Wiki_Public/
│
├─ AGENTS.md
│  └─ 저장소를 사용하는 AI Agent의 공통 작업 규칙
│
├─ raw/
│  ├─ KoreaICT/              # 개발 교육 과정 학습 기록
│  │  ├─ 과목별 폴더
│  │  │  ├─ 날짜별 폴더
│  │  │  │  └─ 날짜별 학습 정리·메모
│  │  │  ├─ 교육 자료/
│  │  │  └─ 과목 총정리/
│  │  └─ ...
│  ├─ PersonalStudy/         # 개인 학습 기록
│  ├─ PersonalProjects/      # 개인 프로젝트 관련 기록
│  └─ References/            # 참고 자료
│
├─ wiki/
│  ├─ index.md           # Wiki 전체 카탈로그
│  ├─ log.md             # 주요 Wiki 작업 기록
│  ├─ guide/             # 독립적으로 따라 할 수 있는 프로젝트 가이드
│  ├─ study-guides/      # 과목별 통합 복습 자료
│  ├─ summaries/         # 수업·자료 단위 요약
│  ├─ concepts/          # 개념·문법·패턴·오류 해결
│  ├─ entities/          # 기술·도구·프레임워크
│  ├─ comparisons/       # 기술과 접근 방식 비교
│  ├─ queries/           # 재사용 가치가 있는 질의·답변
│  └─ _meta/             # 운영 및 검증 관련 문서
│
└─ .agents/
   ├─ skill-state.json   # Skill 상태 관리
   └─ skills/            # AI Agent가 재사용할 수 있는 작업별 Skill
```

---

## AI-assisted Knowledge Management

이 저장소에서 AI는 단순히 질문에 답하는 도구가 아니라, **지식을 유지·검증·연결하는 보조 도구**로 사용합니다.

### `AGENTS.md`

`AGENTS.md`에는 저장소를 다루는 AI Agent가 공통으로 따라야 하는 규칙을 정의했습니다.

예를 들어 새로운 작업을 시작할 때 다음 순서로 기존 맥락을 확인하도록 구성되어 있습니다.

```text
AGENTS.md
   ↓
wiki/index.md
   ↓
wiki/log.md
   ↓
관련 Wiki 페이지
   ↓
관련 Skill
   ↓
필요한 raw 원본
```

이를 통해 새로운 AI 세션에서도 이전 작업 방식과 지식 구조를 다시 설명하는 비용을 줄이고, 가능한 한 기존 문서와 근거를 먼저 확인하도록 했습니다.

---

## Reusable AI Skills

반복적으로 사용될 가능성이 높거나, 해결 과정에서 중요한 시행착오와 검증 절차가 발견된 작업은 `.agents/skills/`에 **재사용 가능한 Skill** 형태로 보존합니다.

현재 저장소에는 다음과 같은 작업용 Skill이 포함되어 있습니다.

| Skill | 역할 |
|---|---|
| `llm-wiki-vault` | Wiki ingest, 질의 보존, 링크·출처·구조 관리 |
| `creating-build-and-learn-guides` | 초심자용 프로젝트 제작·학습 가이드 작성 |
| `evidence-aware-content-auditing` | 문서·코드·데이터를 근거 중심으로 검토 |
| `local-file-cleanup` | 파일·폴더 정리 전후 안전 점검 |
| `aws-architecture-interview-drawio` | 실제 프로젝트 근거를 바탕으로 AWS 구조 확인 및 다이어그램 작성 |
| `applied-ml-project-scoping` | ML 프로젝트의 데이터·라벨·실현 가능성 검토 |
| `python-jupyter-study-support` | Python·Jupyter 학습 및 실행 문제 진단 |
| `company-interview-prep` | 범용·회사별 개발자 면접 교재와 프로젝트 방어 준비 |
| `company-job-analysis` | 회사·채용공고 조사와 지원·입사 의사결정 |
| `conversation-handoff` | 명시적으로 요청한 대화·작업 인계 |
| `high-assurance-delivery` | 명시적으로 요청한 고도화 제작·수정·검증 |
| `rewriting-developer-job-self-introductions` | 기존 개발자 이력서·자기소개서 재구성 |
| `skill-lifecycle-management` | Skill 생성·개선·상태 관리·정리 |

Skill은 특정 대화 한 번에만 사용할 답변이 아니라, 이후 유사한 작업에서도 다시 활용할 수 있는 **절차와 판단 기준**을 저장하는 용도로 사용합니다.

---

## Skill Lifecycle & Human-in-the-loop

Skill은 만들어두고 방치하지 않고 상태를 관리합니다.

```text
필요성 발견
    ↓
기존 Skill 검색
    ↓
기존 Skill 개선 또는 신규 Skill 생성
    ↓
검증
    ↓
사용
    ↓
개선 필요 여부 재평가
    ↓
active / stale / deprecated / archived
```

새로운 Skill을 무조건 계속 추가하기보다는 기존 Skill에서 해결할 수 있는지 먼저 확인하고, 중복되는 책임은 가능한 한 하나의 Skill로 통합합니다.

또한 Skill의 생성, archive, 삭제처럼 저장소의 동작 방식에 영향을 주는 변경은 AI가 임의로 처리하지 않고 **사용자 확인과 복구 가능성을 고려하도록 규칙을 두었습니다.**

이를 통해 AI가 지식을 자동으로 바꾸는 구조가 아니라, **사람이 최종 판단을 유지하는 Human-in-the-loop 방식**으로 운영합니다.

---

## Wiki Knowledge Layer

`wiki/`는 원본 학습 기록을 다시 활용하기 위한 구조화된 지식 레이어입니다.

단순 날짜별 노트뿐 아니라 목적에 따라 서로 다른 문서 유형으로 분리합니다.

| 유형 | 활용 목적 |
|---|---|
| `summary` | 하루·단원·실습의 학습 흐름 복원 |
| `concept` | 반복해서 참고할 개념·원리·오류 해결 |
| `entity` | 기술·도구·프레임워크 단위 지식 |
| `comparison` | 여러 접근 방식의 차이와 선택 기준 |
| `query` | 다시 활용할 가치가 있는 질문과 답변 |
| `study-guide` | 특정 과목을 한 문서에서 전체 복습 |
| `guide` | 처음부터 결과물까지 직접 따라 하는 프로젝트 제작 가이드 |

각 문서는 관련 문서와 Obsidian 링크로 연결하여 단순 파일 모음보다 **서로 연결된 지식베이스**로 활용할 수 있도록 구성했습니다.

---

## Learning Areas

이 Wiki에는 개발 교육 과정과 개인 학습을 통해 다룬 다음 분야의 기록이 포함되어 있습니다.

`Java` · `Oracle` · `SQL` · `HTML` · `CSS` · `JavaScript` · `jQuery` · `Spring Boot` · `Spring Security` · `JPA` · `React` · `TypeScript` · `Linux` · `Docker` · `Git/GitHub` · `AWS` · `CI/CD` · `Python` · `Machine Learning` · `LLM`

학습 범위는 계속 확장되고 있으며, 단순 기술 목록보다는 **실제 수업·실습·프로젝트에서 어떤 흐름으로 학습하고 적용했는지 기록하는 것**을 중요하게 생각합니다.

---

## 추천 탐색 순서

처음 방문했다면 다음 순서로 보는 것을 권장합니다.

### 1. [`AGENTS.md`](./AGENTS.md)

이 저장소가 어떤 방식으로 운영되는지 확인할 수 있습니다.

### 2. [`wiki/index.md`](./wiki/index.md)

현재 Wiki에 정리된 지식 문서를 한눈에 볼 수 있는 전체 카탈로그입니다.

### 3. [`wiki/study-guides/`](./wiki/study-guides/)

과목별로 학습 내용을 통합해 복습하기 위한 문서입니다.

### 4. [`wiki/guide/`](./wiki/guide/)

특정 결과물을 처음부터 직접 구현할 수 있도록 구성한 독립 프로젝트 가이드입니다.

### 5. [`.agents/skills/`](./.agents/skills/)

학습과 프로젝트 과정에서 반복적으로 활용할 수 있도록 정리한 AI Agent 작업 절차를 확인할 수 있습니다.

---

## 이 저장소를 통해 보여주고 싶은 것

이 저장소는 특정 기술을 얼마나 많이 알고 있는지를 나열하기 위한 저장소라기보다,

> **배운 내용을 기록하고, 다시 검증하고, 구조화하고, 필요할 때 재사용할 수 있는 지식으로 발전시키는 과정**

을 보여주기 위한 저장소입니다.

새로운 기술이나 문제를 만났을 때 일회성으로 해결하고 끝내기보다, 해결 과정에서 얻은 지식을 다음 학습과 프로젝트에서도 활용할 수 있도록 지속적으로 정리하고 개선하고 있습니다.
