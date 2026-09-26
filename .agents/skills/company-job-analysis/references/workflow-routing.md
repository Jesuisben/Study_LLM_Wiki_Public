# Workflow Routing and Domain State

## Authority separation
회사분석 도메인 상태는 문서/업무 의미를 나타낸다. runtime continuation state는 실행 연속성을 나타낸다. 도메인 상태와 runtime 상태를 합치거나 서로의 상태명으로 대체하지 않는다.

## Domain states
- `INITIAL`: 유효한 Canonical Master가 없고 최초 회사 자료를 처리하는 시작 상태.
- `ACCUMULATING`: Master가 존재하고 현재 회사 집합에 대한 Final Integration 전 신규 회사/공고를 누적하는 상태.
- `READY_FOR_FINAL_INTEGRATION`: 사용자가 수집 완료·최종정리·전체비교 의도를 명시하여 Final Integration 또는 Re-Integration 범위가 준비된 routing 상태.
- `CURRENT`: 현재 회사 집합과 최종 비교·두 순위·최종등급·두 요약이 모두 일치하는 상태.
- `STALE_AFTER_NEW_COMPANY`: CURRENT 이후 신규 회사가 추가되어 기존 최종 결과가 전체 최신 집합을 대표하지 못하는 상태.

## Closed operation enum
`HELP` | `INITIAL_BUILD` | `ACCUMULATE` | `POST_FINAL_ACCUMULATE` | `FINAL_INTEGRATION` | `RE_INTEGRATION` | `REVIEW_COMPLETE` | `CURRENT_STATUS_ONLY` | `BLOCKED_SOURCE_AMBIGUITY`

## Resolution order
1. HELP intent를 가장 먼저 판별한다.
2. HELP에서는 심층 웹조사를 시작하지 않는다.
3. 유효한 `회사분석_마스터.md` 존재와 control metadata를 확인한다.
4. 첨부/현재 신규 회사 자료를 inventory한다.
5. 각 자료가 신규 회사인지, 기존 회사의 새 공고인지, 단순 중복인지, identity가 모호한지 판별한다.
6. explicit final intent(`최종정리`, `전체 비교`, `회사 추가 다 끝남` 등)를 확인한다.
7. 아래 결정표로 정확히 하나의 operation을 선택한다.


## REVIEW_COMPLETE explicit routing
- `@회사분석 검토완료`는 explicit command다. 자동 검토완료는 금지한다.
- `@회사분석 검토완료` + selector 없음 + `CURRENT` + ACTIVE 대상 1개 이상 -> `REVIEW_COMPLETE(full)`. mutation 전에 대상 C-ID 수/범위 미리보기(preview)를 제시하고 사용자 승인을 받아야 한다.
- `@회사분석 검토완료 <C-ID list>`는 explicit selector를 사용한 `REVIEW_COMPLETE(partial)`이며, 지정한 ACTIVE C-ID만 대상으로 하고 동일한 preview/승인 gate를 적용한다. 회사명 selector가 명시되면 identity ambiguity가 없을 때만 Canonical C-ID로 resolve하고, ambiguous name은 mutation 전에 block한다.
- selector 없음 + non-`CURRENT` -> full review completion을 실행하지 않고 `@회사분석 최종정리` 또는 explicit C-ID selector 사용을 안내한다.
- REVIEWED-only / unknown / ambiguous selector는 mutation 전에 block한다.
- `REVIEWED`는 company 전체가 아니라 posting-scoped 상태다. 동일 company + 동일 reviewed posting은 duplicate로 억제하며, 동일 company + materially new posting은 기존 C-ID(동일 C-ID) 아래 ACTIVE/UNREVIEWED로 재활성화한다.

## Decision table
- Master 없음 + 회사 자료 있음 -> `INITIAL_BUILD`; 최초 회사 ID는 C001부터 시작하고 final-comparison state는 NOT_BUILT.
- `NOT_BUILT` Master + 신규 자료 -> `ACCUMULATE`; 기존 ID/상세분석 보존, 신규 회사만 추가, 전체 순위 생성 금지.
- `NOT_BUILT` Master + explicit final intent + 신규 자료 없음 -> `FINAL_INTEGRATION`; `READY_FOR_FINAL_INTEGRATION`을 거쳐 **Final Posting Freshness Purge**를 먼저 수행한다. 현재 Master에 이미 분석된 공고만 fresh 검증하며 신규 공고를 탐색·자동 추가하지 않는다. ACTIVE survivor가 있으면 성공 시 `CURRENT`, ACTIVE survivor가 **0개**이면 REVIEWED/stable history를 보존한 `ACCUMULATING / NOT_BUILT` Master로 종료한다.
- `CURRENT` + 신규 회사 -> `POST_FINAL_ACCUMULATE` -> 결과 domain state `STALE_AFTER_NEW_COMPANY`; 기존 Final은 stale이며 임시 글로벌 순위를 만들지 않는다.
- `STALE_AFTER_NEW_COMPANY` + 신규 자료 -> `ACCUMULATE`; stale 상태 유지.
- `STALE_AFTER_NEW_COMPANY` + explicit final intent -> `RE_INTEGRATION`; **Final Posting Freshness Purge**를 먼저 수행한 뒤 ACTIVE survivor가 있으면 성공 시 `CURRENT`, ACTIVE survivor가 **0개**이면 REVIEWED/stable history를 보존한 `ACCUMULATING / NOT_BUILT` Master로 종료한다.
- `CURRENT` + 신규 자료 없음 + final intent 없음 -> `CURRENT_STATUS_ONLY`; material change 없으면 이미 current임을 보고하고 불필요한 재조사를 하지 않는다.
- `CURRENT` + explicit final intent + material change 없음 -> `CURRENT_STATUS_ONLY`; 이미 current인 final-result set을 그대로 유지하고 Final/Re-Integration을 다시 실행하지 않는다.
- `CURRENT`에서 explicit final intent가 반복되어도 refresh를 정당화할 material freshness/change가 새로 확인되지 않으면 `CURRENT_STATUS_ONLY`가 결정적 결과다. 다만 analyzed posting의 마감 가능성처럼 currentness를 materially 흔드는 freshness risk가 있으면 기존 closed operation 의미 안에서 Final/Re-Integration 경로를 선택하고 **Final Posting Freshness Purge**를 실행한다. 새 operation enum을 만들지 않는다.
- evidence-based disambiguation 후에도 회사/법인 identity가 ID·근무지·고용판단을 바꿀 수준으로 모호함 -> `BLOCKED_SOURCE_AMBIGUITY`.
- Master 없음 + 회사 자료 없음 + HELP 아님 -> 필요한 입력과 NEXT ACTION만 안내한다. 임의 회사를 만들지 않는다.

## Identity and duplicate rule
신규 글로벌 ID 발급 전에 반드시 동일회사/다른공고/중복 자료 여부를 판별한다. 법인명, 주소, 공식 도메인, 사업분야, 실제 근무지, 공고 문구, 모집 직무를 교차확인한다. 같은 회사의 다른 공고라고 해서 새 글로벌 회사 ID를 자동 발급하지 않는다. 같은 회사의 서로 다른 posting을 따로 추적할 필요가 있으면 C-ID 아래 company-local posting/history 식별자를 사용한다.

## No-URL rule
URL 부재만으로 질문하거나 중단하지 않는다. 회사명·법인명·직무·근무지·사업내용·공고 문구와 웹조사를 먼저 사용한다. 사용할 수 있는 증거를 모두 적용한 뒤에도 identity가 의사결정을 바꿀 수준으로 모호할 때만 최소 질문 또는 blocker를 사용한다.

## Preservation and transition rules
- C-ID는 영구 company identity key이며 accumulation, REVIEW_COMPLETE, Final/Re-Integration에서 재번호화하거나 다른 회사에 재사용하지 않는다. ACTIVE 상세분석은 특별한 오류 근거 없이 축약·삭제하지 않되 explicit REVIEW_COMPLETE가 승인된 target은 compact REVIEWED baseline으로 전환할 수 있다.
- 새 증거로 correction이 필요하면 수정 이유와 근거를 남긴다.
- `CURRENT`에서 신규 회사가 확인되는 즉시 active final 결과의 currentness를 무효화한다.
- `STALE_AFTER_NEW_COMPANY`에서는 오래된 Final 섹션을 참고 근거로 보존할 수 있으나 현재 순위로 제시하지 않는다.
- Final/Re-Integration이 성공하려면 final comparison, application priority, offer/acceptance priority, final grades, practical summary, one-page summary가 동일 회사 집합을 가리켜야 한다.

## Final Posting Freshness Purge routing invariant
Final Posting Freshness Purge는 explicit final intent로 `FINAL_INTEGRATION` 또는 `RE_INTEGRATION`을 실행할 때만 수행한다. 범위는 현재 Canonical Master에 **이미 심층분석된** company/posting set이다. 최종정리 중 **신규 공고를 자동 탐색·추가하지 않는다**. `UNCERTAIN`만으로 자동 삭제하지 않는다. survivors는 기존 stable C-ID를 유지하고 historical gap을 허용하며 **재번호화하지 않는다**. REVIEWED baseline은 current ranking에서 제외하고 그대로 보존한다. ACTIVE survivors가 **0개**이면 `CURRENT` final set을 강제로 만들지 않고 `ACCUMULATING / NOT_BUILT`로 남긴다.
