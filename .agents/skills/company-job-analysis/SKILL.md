---
name: company-job-analysis
description: "회사와 채용공고를 심층 조사하고 사용자 근거와 비교해 지원·입사 의사결정을 돕고 `회사분석_마스터.md`를 누적 관리해야 할 때 사용한다."
metadata:
  author: "Repository owner"
  version: "1.1.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "company-research, job-analysis, decision-support, evidence, canonical-master"
---

# Company Job Analysis

## 목적

대표 명시 호출 예시는 `@회사분석`이다. 저장소에서는 `AGENTS.md` 라우팅 또는 명시적인 회사분석 요청으로 사용한다. 이 Skill은 승인된 4개 Golden Manual Workflow를 단순 요약하지 않고, 회사·채용공고 심층조사, 사용자 적합도·성장성·근무조건 판단, Canonical Master 누적, Final/Re-Integration, 지원/입사 의사결정, NEXT ACTION을 상태 기반으로 의미적으로 대체한다.

## 가장 중요한 규칙

1. 명시적인 회사분석 요청 또는 `AGENTS.md` 라우팅으로만 사용하며 일반 요청에서 자동 발동하지 않는다.
2. `회사분석_마스터.md`가 cross-chat business source of truth다.
3. C-ID는 한 번 발급되면 영구 company identity key다. accumulation, REVIEW_COMPLETE, Final/Re-Integration 어디에서도 재번호화하거나 다른 회사에 재사용하지 않는다. historical gap은 정상이며 신규 global ID 발급 전 동일회사/새공고/중복을 판별한다.
4. Golden 분석 항목은 **최소 기준**이며 **상한선이 아니다**. 의사결정을 바꾸는 중요정보는 자율 확장 조사한다.
5. `[확인된 사실]`, `[합리적 추론]`, `[확인 필요]`를 구분한다.
6. 사용자 제공 또는 workspace/repository sources에 없는 경험을 만들지 않고 팀 기능을 사용자 개인 구현으로 승격하지 않는다.
7. 기존 ACTIVE 상세분석은 특별한 correction 근거 없이 축약·삭제·재작성하지 않는다. 단, 사용자가 명시적으로 승인한 `REVIEW_COMPLETE`에서는 선택된 posting을 REVIEWED compact baseline으로 전환하면서 해당 ACTIVE 상세분석을 제거할 수 있다.
8. `CURRENT` Master에 신규 회사가 추가되면 old Final currentness를 무효화하고 `STALE_AFTER_NEW_COMPANY`로 전환한다.
9. 지원 우선순위와 합격했을 때 입사 우선순위는 별도 산출물이다.
10. Re-Integration 후 active current final-result set은 정확히 한 벌이다.
11. `CURRENT`에는 전체 최종 비교, 지원 우선순위, 합격했을 때 입사 우선순위, 최종등급/회사 전체 반영 상태, `최종 실전 요약본`, `마지막 1페이지 초압축본`을 포함하는 active current final-result set이 정확히 한 벌 필요하다.
12. `@회사분석 사용법`은 HELP-only이며 deep analysis를 시작하지 않는다.
13. 단순 `@회사분석`은 상태명 입력을 요구하지 않고 Master/자료/intent를 보고 operation을 자동 결정한다.
14. 장시간 작업의 실행 연속성은 현재 agent/runtime의 안전한 continuation mechanism을 사용하며 이 Skill은 경쟁 상태머신을 만들지 않는다.
15. `@면접준비`의 면접교재·예상질문·답변·기술/프로젝트 방어 책임을 흡수하지 않는다.
16. 모든 의미 있는 작업의 completion contract 누락은 행동 실패다.

## 명시 호출 및 Operation Resolution

`@회사분석`, `@회사분석 사용법`, `@회사분석 최종정리`, `@회사분석 검토완료`, `@회사분석 검토완료 C105 C108`, `@회사분석 전체 비교해줘`, `@회사분석 이제 회사 추가 다 끝났어`를 지원한다. `검토완료`는 자동 실행이 금지된 explicit lifecycle command이며 selector가 없으면 전체 ACTIVE scope, C-ID selector가 있으면 부분 scope를 대상으로 한다. 사용자에게 내부 state 이름을 선택하게 하지 않는다.

모든 호출은 먼저 `references/workflow-routing.md`를 따른다. HELP intent를 가장 먼저 판별하고, Canonical Master authority/validity, source inventory, company identity/duplicate relation, explicit final intent를 확인한 뒤 정확히 하나의 operation을 결정한다.

Closed operations: `HELP`, `INITIAL_BUILD`, `ACCUMULATE`, `POST_FINAL_ACCUMULATE`, `FINAL_INTEGRATION`, `RE_INTEGRATION`, `REVIEW_COMPLETE`, `CURRENT_STATUS_ONLY`, `BLOCKED_SOURCE_AMBIGUITY`.

## 입력 / Source Inventory

첨부 PDF/이미지/스프레드시트/텍스트/URL과 현재 workspace/repository sources를 실제로 확인하며, 스프레드시트는 필요한 시트와 표까지 확인한다. 기존 Master가 있으면 먼저 control metadata, company index, C-ID, final currency, user decision profile을 fresh-read한다. URL 부재만으로 즉시 질문하지 않는다. source identity가 material하게 모호할 때만 evidence-based disambiguation 뒤 최소 질문/block을 사용한다.

## Canonical Master

`references/master-contract.md`와 `templates/company-analysis-master.md`를 따른다. Canonical filename은 정확히 `회사분석_마스터.md`다. `CA-MASTER-1`은 legacy read-compatible input이고 신규/검토완료 migration 이후 Canonical output은 `CA-MASTER-2`를 사용한다. 이전 valid Master는 새 candidate가 final verification을 통과해 promotion되기 전까지 known-good로 유지한다. interrupted/failed candidate를 Canonical로 취급하지 않는다.

## 회사 식별 및 중복 판정

`references/workflow-routing.md`와 `references/research-evidence-policy.md`를 따른다. 회사명·법인명·주소·공식 도메인·사업분야·실제 근무지·직무·공고 문구를 교차확인한다. 같은 회사의 다른 공고라고 해서 새 global C-ID를 자동 발급하지 않는다. 필요하면 기존 C-ID 아래 company-local posting/history를 관리한다.

## 조사·근거·사용자 적합도

`references/analysis-standard.md`, `references/research-evidence-policy.md`, `references/user-decision-profile.md`가 normative 기준이다. 회사 자체·사업·공고·실제 예상업무·기술스택·사용자 적합도·고용형태·신입 성장·1년/2~3년 경력가치·SI/SM/솔루션/상주/파견/출장·연봉/복지/업무강도·현실 통근·장점·위험·미확인사항·면접 확인질문·자율 발견 중요정보를 evidence가 허용하는 깊이까지 조사한다. 후반 회사의 깊이를 입력량 때문에 임의 축소하지 않는다.

## 상태별 실행

### INITIAL_BUILD
Master 없음 + 신규 회사 자료. C001부터 시작한다. deep research와 user-fit 비교를 수행하고 complete Master candidate를 만든다. 전체 최종비교 상태는 `NOT_BUILT`이며 global 1..N 순위를 만들지 않는다.

### ACCUMULATE
`NOT_BUILT` 또는 stale Master + 신규 자료. 기존 C-ID/상세분석 보존, 중복판정 후 실제 신규 회사만 next ID부터 동일 깊이로 추가한다. `NOT_BUILT`면 유지하고 stale이면 stale을 유지한다. 전체 temporary ranking을 만들지 않는다.

### POST_FINAL_ACCUMULATE
`CURRENT` + 신규 회사. 기존 전체 회사를 다시 조사하지 않고 신규 회사/공고만 동일 기준으로 처리한다. 신규 회사 추가가 확정되면 `STALE_AFTER_NEW_COMPANY`; old final sections는 current로 제시하지 않고 임시 global ranking을 만들지 않는다.

### FINAL_INTEGRATION / RE_INTEGRATION
`references/final-integration.md`를 따른다. valid Master + explicit final intent에서만 실행한다. 먼저 **Final Posting Freshness Purge**로 Master에 이미 심층분석된 공고만 fresh 검증하며, 신규 공고를 탐색·자동 추가하지 않는다. confirmed closed ACTIVE posting은 current 후보에서 제거하되 stable C-ID는 재번호화하지 않고 REVIEWED baseline을 건드리지 않는다. ACTIVE survivor가 0개면 REVIEWED/stable history를 보존한 `ACCUMULATING / NOT_BUILT` Master로 종료하고 final ranking을 만들지 않는다. ACTIVE survivor가 있으면 기존 research를 재사용하고 ranking-changing recent/contradictory/high-impact facts만 필요시 refresh한다. 지원 우선순위와 합격했을 때 입사 우선순위를 분리하고 final grades, one active final set, `최종 실전 요약본`, `마지막 1페이지 초압축본`을 완성한다. 성공적으로 final verification까지 끝난 뒤에만 `CURRENT`.


### REVIEW_COMPLETE
`@회사분석 검토완료`는 사용자가 실제 검토를 끝낸 ACTIVE posting을 `REVIEWED` compact baseline으로 전환하는 명시적 operation이다. `REVIEWED`는 회사 전체가 아니라 posting 단위이며, 자동 실행은 금지한다. selector 없음은 CURRENT의 전체 ACTIVE scope, C-ID selector는 지정한 ACTIVE 대상만 처리한다. 회사명 selector는 identity ambiguity가 없을 때만 C-ID로 resolve하며 ambiguous name은 mutation 전에 block한다. mutation 전에 대상 미리보기와 사용자 승인을 요구한다.

성공 시 대상 posting의 중복 판정에 필요한 company/posting identity, direct/canonical URL 또는 explicit-none cue, fingerprint, 검토일, 당시 판단을 baseline에 남기고 해당 ACTIVE 상세분석을 제거한다. 부분 처리에서도 기존 active final-result set은 더 이상 현재 ACTIVE 집합과 일치하지 않으므로 제거하고 `ACCUMULATING / NOT_BUILT`로 저장한다. 동일 reviewed posting은 다음 후보에서 억제하고, materially new posting은 동일 회사의 기존 C-ID로 다시 ACTIVE/UNREVIEWED 상태로 재활성화한다. 별도 긴 archive 파일은 생성하지 않는다.

### CURRENT_STATUS_ONLY
material new input이나 final refresh 필요가 없으면 current 상태를 설명하고 불필요한 재조사/재작성 없이 NEXT ACTION만 제공한다. 이미 `CURRENT`인 Master에서 사용자가 `최종정리`/`전체 비교` 같은 final intent를 다시 표현해도 refresh를 정당화할 material freshness/change가 없으면 이 operation으로 deterministic하게 닫고 Final/Re-Integration을 다시 실행하지 않는다.

### HELP
`@회사분석 사용법`은 심층분석을 시작하지 않는다. 짧게 다음을 안내한다: 처음은 같은 workspace/context의 새 conversation/session + 회사 약 5개 자료 + `@회사분석`; 누적은 latest Master + 신규 자료 + `@회사분석`; 수집 완료는 latest Master + `@회사분석 최종정리`; 사용자가 실제 검토를 끝내면 explicit `@회사분석 검토완료`; 그 다음 새 탐색/누적 사이클. 검토완료는 자동 실행하지 않는다.

## @면접준비 책임 경계

`@회사분석`은 회사/공고 조사, 사용자 적합도, 성장성, 고용조건, 출퇴근, 지원·입사 의사결정, Master 누적을 담당한다. `@면접준비`가 담당하는 실제 면접교재, 예상질문, 답변작성, 기술/프로젝트 방어를 흡수하지 않으며 자동 실행하지 않는다. 면접 단계가 다음이라면 회사분석 결과의 handoff summary와 paste-ready `@면접준비` prompt만 준비한다.

## Candidate Verification and Promotion

새 Master candidate의 production/integration이 끝난 뒤 structural validator, detailed/final state consistency, ID invariants, evidence/summary coherence, current/stale logic을 final verification한다. correction이 생기면 영향을 받은 verification을 다시 수행한다. 모든 required checks가 current일 때만 candidate를 latest Canonical로 promote한다.

## Completion / NEXT ACTION

모든 의미 있는 operation은 `references/completion-next-action.md`를 따른다. `사용자 수동 조치`, `최신 Canonical`, `다음 단계`, `다음 새 채팅 필요 여부`, `다음에 첨부해야 할 파일`, `다음 채팅 복붙 프롬프트` 중 하나라도 누락되면 실패다.


## Release-quality behavior contract

Golden workflow preservation은 `references/golden-manual-workflow.md`, requirement traceability는 `references/semantic-equivalence-matrix.md`, AC-01~AC-23 및 baseline pressure semantics는 `references/acceptance-scenarios.md`를 따른다. deterministic validators는 qualitative research truth를 대신하지 않으며 independent semantic review가 별도로 필요하다.
