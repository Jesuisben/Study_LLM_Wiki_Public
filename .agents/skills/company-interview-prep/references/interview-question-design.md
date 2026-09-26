# Interview Question Design vNext

## 질문을 만들기 전에 질문 inventory를 만든다

면접 준비는 즉흥적으로 질문을 생성하는 작업이 아니다. 먼저 실제 source에서 모든 질문·방어 주제를 inventory한다.

- Academy raw question / prompt
- resume / self-introduction / application claim
- project / portfolio / GitHub defense topic
- Universal Web Developer Core
- Company Overlay
- additional expected question

그 다음 semantic normalization / deduplication을 수행한다.

## Question Routing

질문은 다음 lane 중 하나로 보낸다.

### PERSONALIZED_COLLABORATIVE

사용자의 실제 경험·수치·선호·입장·성격·갈등·감정·선택 이유·행동·개인 서사에 의존한다.

예:

- 자기소개
- 왜 개발자인가
- 성격 장단점
- 협업 갈등
- 가장 힘들었던 경험
- 강점/약점
- 희망연봉
- 야근/출장
- 입사 가능일
- 장기근무
- 마지막 할 말
- 왜 이 회사인가
- 왜 이 직무인가

이 lane은 `references/personalized-answer-workshop.md`로 보낸다.

### AUTONOMOUS_TECHNICAL

공식 개념·프로젝트 코드·확인 가능한 자료를 근거로 객관적으로 작성할 수 있다.

예:

- DI / IoC
- Spring Security 인증 흐름
- JPA 영속성 컨텍스트
- SQL JOIN
- React Router
- HTTP method / status code
- REST API
- Java collection
- transaction
- index

기술 질문은 사용자의 승인 없이도 필요한 근거를 수집해 작성할 수 있지만, 프로젝트에 적용했다고 말하려면 Evidence Audit을 통과해야 한다.

## Semantic Family / Deduplication

표면 문구가 아니라 다음 셋을 비교한다.

1. intent
2. required answer components
3. required depth

셋이 모두 동등하면 semantic duplicate로 묶을 수 있다. 대표 질문은 **raw source-exact wording** 중 하나를 사용한다. 새 합성 질문을 만들지 않는다.

다음은 분리한다.

- 정의 vs 프로젝트 적용
- 정의 vs 동작 흐름
- 장점 vs 단점
- 인증 vs 인가
- `React Router란?` vs `AppRoutes.tsx가 무엇을 하나요?`
- `JPA란?` vs `영속성 컨텍스트란?`
- `프로젝트 맡은 파트는?` vs `프로젝트에서 어려웠던 점은?`

## Main Answer Scope

본답변은 literal question component + attached Academy required slots + explicit user additions에 우선한다.

질문 밖 내용은 세 가지 중 하나로 처리한다.

- optional supporting evidence
- follow-up question
- 준비 메모

질문 밖 내용으로 본질문 답변을 흐리면 실패다.

## Follow-up Design

좋은 꼬리질문은 본질문의 required slot을 다시 묻는 것이 아니라 **깊이를 확장**한다.

예:

- DI 정의 → constructor injection 장점 → 테스트성 → 프로젝트 적용
- JWT 정의 → 생성/검증 흐름 → 만료/로그아웃 → 프로젝트 적용
- timeout 복구 경험 → 왜 retry인가 → idempotency → 중간 저장 → 재개 전략

질문을 쪼개는 것이 아니라 defense depth를 확장한다.

## Personal answers and lock

개인화 질문은 fact sufficiency와 answer collaboration을 분리한다. 자료로 사실이 확인돼도 자동 확정하지 않는다. workshop을 통해 user decision을 받아 `LOCKED` 또는 legitimate deferment 상태로 정리한다.

## Company-dependent generic questions

범용 모드에서 회사 정보가 없으면 회사별 지원동기/사업 이해/희망연봉의 회사 근거를 위조하지 않는다. 질문은 Coverage에 남기고, 회사별 모드에서 완성한다.

## Coverage invariant

회사의 S+/S/A/B Priority Map은 질문의 학습 깊이와 순서를 바꾸지만, 다음을 삭제하는 권한이 없다.

- Academy Required Pool
- Resume / Project Defense
- Universal Web Developer Core
- approved Additional Generic Questions

Company Overlay는 추가되는 층이다.
