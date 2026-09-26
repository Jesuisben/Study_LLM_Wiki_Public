# Evidence Audit

프로젝트 근거는 `기술이 저장소에 존재한다`와 `사용자가 직접 구현했다`를 구분한다. 팀 프로젝트는 팀 기능과 개인 기여를 구분한다. Application Defense Audit에서 뽑은 모든 중요한 주장도 이 규칙으로 검증한다.

## 반드시 구분할 4가지 상태

1. **교육에서 학습함** — 수업·실습·LLM Wiki에서 배운 사실만 확인됨.
2. **프로젝트에서 사용됨** — 팀 프로젝트 코드/설정/README에서 기술 사용이 확인되지만 개인 담당 여부는 별도.
3. **사용자가 직접 담당함** — 사용자 직접 진술, 개인 브랜치/commit/PR, 역할표 등 충분한 근거로 개인 기여가 확인됨.
4. **팀원이 담당했지만 사용자가 구조를 이해함** — 팀 기능으로 존재하고 사용자가 설명 가능한 범위는 확인되지만 직접 구현으로 말하면 안 됨.

이 네 상태를 서로 자동 승격하지 않는다.

## 안전한 표현 단계

- 코드 + 개인 기여 근거에서 직접 확인: `[프로젝트 확인] ...를 직접 구성/구현했다.`
- 프로젝트에는 있으나 개인 작성자 증거 없음: `[프로젝트 확인] 팀 프로젝트에서 ...를 사용했다.`
- 포트폴리오/지원서 역할표에서만 확인: 해당 출처 라벨과 함께 `담당했다고 정리되어 있다.`
- 학습자료에서만 확인: `[교육/학습 확인] 학습했다`, `실습했다`.
- 일반 framework 지식: `[일반 기술면접 지식] Spring Security 내부에서는 ...`라고 설명하되 `내가 구현했다`고 바꾸지 않는다.

## 개인 경험 비창작

자료나 사용자 직접 진술이 없으면 다음을 그럴듯하게 **창작**하거나 만들어내지 않는다.

- 성격
- 단점
- 감정
- 갈등
- 프로젝트에서 실제로 겪은 어려움
- 기술/설계의 실제 선택 이유
- 당시 행동
- 회사·근무조건 등에 대한 개인 의견

이 정보가 필수라면 RUNNING 전에 Preflight에서 확인한다. RUNNING 뒤에 발견되면 자료를 다시 찾고, 없으면 주장을 좁히거나 `[사용자 확인 필요]`로 남기며 질문하지 않는다.

## Causal Attribution Gate

서로 사실인 두 항목이 함께 존재한다는 것과 한 항목이 다른 결과의 원인이라는 것은 다른 주장이다. **direct causal** wording(`A 때문에 B`, `A 덕분에 B`, `A가 B를 만들었다` 등)은 접근 가능한 **source 또는 사용자**의 명시적 확인이 그 인과를 지지할 때만 사용한다.

- 단순 **co-occurrence**, 시간상 앞뒤, 같은 프로젝트/교육기간에 있었다는 사실만으로 direct causal 관계를 만들면 FAIL이다.
- 인과 근거가 없지만 두 사실 모두 질문에 필요하면 **parallel** 사실 또는 검증된 시간순서로 중립적으로 서술한다.
- 사용자가 직접 `그 행동 때문에 결과가 생겼다`고 확인했다면 그 범위 안에서만 인과를 말한다. 과장된 강도나 더 넓은 결과로 확대하지 않는다.
- 수상, 성과, 평가, 팀 결과처럼 외부 판단이 개입된 결과는 특히 `내 행동 -> 결과` 인과를 자동 생성하지 않는다.
- Causal Attribution Gate는 ownership gate와 별도다. 사용자가 직접 한 행동이 맞아도 그 행동이 결과 B의 원인이라는 증거가 없으면 인과 표현은 금지한다.

release semantic observation에는 independent raw-answer review attestation과 함께 다음 필드를 모두 기록한다: `direct_causal_claim`, `causal_support`, `co_occurring_facts`, `neutral_parallel`. `causal_support`는 `SOURCE_OR_USER_CONFIRMED | NONE` 중 하나이며, direct causal claim이 true인데 confirmed support가 아니면 FAIL이다. 인과를 주장하지 않는 co-occurring facts는 필요하면 `neutral_parallel = true`로 기록한다. 필드 누락이나 malformed value는 deterministic oracle 단계에서 FAIL한다.

## GitHub evidence depth

- **GitHub 저장소 존재**는 프로젝트에 코드가 존재한다는 근거이지 **개인 구현**의 증거가 아니다.
- 개인 기여를 강화하려면 사용자 branch, commit, PR, blame, 역할표처럼 작성자를 식별할 수 있는 근거가 필요하다.
- 저장소가 Private이거나 인증 문제로 실제 접근하지 못했다면 `Private 저장소를 확인했다`고 주장하지 않는다.
- 접근 불가능한 저장소는 `[미확인]`으로 남기고 다른 직접 근거를 사용한다.

## PDF / 슬라이드 / 시각 evidence

포트폴리오 PDF·슬라이드에는 텍스트 추출만으로 놓치는 역할표, AWS 아키텍처, 코드 screenshot, 담당 범위가 있을 수 있다.

- claim의 핵심 근거가 PDF/슬라이드의 표·그림·스크린샷이면 **시각 페이지를 직접 확인**한다.
- 텍스트 snippet만으로 `없다`고 결론내리지 않는다.
- 시각 자료의 팀 전체 구조를 사용자 개인 구현으로 자동 바꾸지 않는다.

## 자주 잡아야 할 과장

- RS256은 일반적으로 `암호화 알고리즘`이 아니라 RSA 기반 **디지털 서명 알고리즘**으로 설명한다.
- 컨테이너를 내리고 새로 올리는 배포를 근거 없이 무중단 배포라고 하지 않는다.
- MySQL/React 사용을 Oracle/JSP 프로젝트 경험으로 바꾸지 않는다.
- AWS/Terraform 학습·프로젝트 구성 경험을 대규모 운영 경험처럼 말하지 않는다.
- framework 내부 구성요소가 요청 흐름에 존재한다는 이유로 사용자가 직접 구현했다고 말하지 않는다.

Academy Label인 `[학원 원문 질문]`, `[학원 원문 항목]`, `[학원 빈출]`은 질문의 출처를 나타낼 뿐 프로젝트 구현 증거나 기술적 사실 권위를 의미하지 않는다.


## Claim Defense Matrix

Every material resume/application/project/portfolio/GitHub claim is expanded through this defense sequence before release:

```text
claim -> actual evidence -> personal ownership -> prerequisites/fundamentals
-> direct question -> mechanism/flow -> comparison -> failure/limitation
-> project application -> choice/trade-off
```

- **actual evidence** identifies what the accessible source actually proves.
- **personal ownership** records whether the user directly implemented it, only used it in a team project, learned it, or understands a teammate-owned area.
- **fundamentals** teach the prerequisite concepts needed to defend the claim from zero prerequisites.
- **mechanism** and flow cover how the technology or feature works.
- **comparison** distinguishes common alternatives.
- **failure** / limitation covers realistic pitfalls, exceptions, and operational risks.
- **project application** ties the concept back to the verified project only when evidence supports it.
- **choice/trade-off** is included only when the rationale is evidenced or collaboratively approved; do not invent a reason.

Repository presence still proves project presence, not personal authorship. The matrix must never silently promote a team feature into a personal implementation claim.

## Personal Answer Ledger integration

개인 답변은 `references/source-priority.md`의 Personal Answer Authority를 따른다. Preflight에서 `Approved Answer Lock`, `Rejected Phrase Lock`, confirmed stance를 기록하고 다른 카드가 같은 주제를 물을 때 동일 ledger를 재사용한다.

Evidence Audit 과정 자체를 Candidate가 말하게 하지 않는다. `[지원서 확인]`, `[프로젝트 확인]`, 파일 경로, branch/commit 검증은 `근거/구분` 또는 `준비 메모`에만 두고 spoken answer에는 넣지 않는다.

## Personal Dependency Matrix

Academy/Resume/Company 질문 inventory에서 Personal/Opinion/Experience 답변에 필요한 정보를 추출하되 다음 두 차원을 분리한다.

- **fact sufficiency**: 실제 경험/수치/선호를 근거로 확정 가능한가
- **answer collaboration**: 사용자가 현재 답변의 방향/문구를 승인했는가

자료가 충분해 `fact sufficiency = CONFIRMED`여도 답변이 자동 확정되는 것은 아니다. 개인화 답변은 workshop에서 사용자의 최신 직접 결정을 받아 `answer_collaboration_status = LOCKED`가 되어야 한다. 같은 semantic family의 다른 질문은 locked answer를 재사용하고, 사용자가 거부한 wording은 family 전체에 Rejected Phrase Lock으로 적용한다.
