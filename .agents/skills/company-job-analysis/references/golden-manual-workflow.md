# Golden Manual Workflow Preservation

이 source의 목적은 기존 네 개의 승인된 수동 프롬프트와 새 explicit review lifecycle를 짧게 요약하는 것이 아니라, 사용자가 기존 네 프롬프트와 새 검토완료 lifecycle을 올바른 순서로 실행했을 때 얻는 행동·상태전이·분석깊이·Canonical 관리·장시간 연속성·NEXT ACTION을 명시 호출 하나로 보존하거나 강화하는 것이다.

## Prompt 1 -> `INITIAL_BUILD`
유효한 Master가 없고 첫 회사 배치가 있을 때 실행한다. 모든 첨부의 실제 내용을 확인하고 같은 회사 자료를 묶으며 `C001`부터 고정 ID를 부여한다. URL이 없어도 외부 심층조사를 수행하고 workspace/repository sources의 사용자 근거와 비교한다. 전체 회사별 상세분석 floor와 자율확장 조사를 수행한다. 최초 complete `회사분석_마스터.md`를 만들고 `NOT_BUILT`를 유지하며 아직 global final ranking을 만들지 않는다. 검증된 최신 Master와 완전한 NEXT ACTION을 제공한다.

## Prompt 2 -> `ACCUMULATE`
`NOT_BUILT` Canonical Master와 신규 자료가 있을 때 실행한다. Master를 fresh-read하여 기준·회사수·last/next ID·index·final state를 확인한다. 신규 자료는 기존 회사와 중복인지, 동일 회사의 다른 공고인지 먼저 판별한다. 기존 ID·상세분석을 특별한 오류 근거 없이 바꾸거나 축약·삭제하지 않는다. 실제 신규 회사만 다음 ID부터 동일 깊이로 추가하고 `NOT_BUILT`를 유지한다. 완전한 latest Master와 NEXT ACTION을 제공한다.

## Prompt 3 -> `FINAL_INTEGRATION` 또는 `RE_INTEGRATION`
유효한 Master와 explicit final intent가 있을 때 실행한다. 먼저 **Final Posting Freshness Purge**로 ACTIVE 영역에 이미 심층분석된 공고들의 현재 지원 가능성을 fresh 검증한다. REVIEWED baseline은 현재 ranking 대상이 아니며 그대로 보존한다. 신규 공고를 탐색·자동 추가하지 않고, confirmed closed ACTIVE 공고를 current 판단에서 제거한다. `UNCERTAIN`은 자동삭제 근거가 아니다. survivor C-ID는 영구 company identity key를 그대로 유지하며 historical gap을 허용하고 **재번호화하지 않는다**. ACTIVE survivor가 0개면 REVIEWED/stable history를 보존한 `ACCUMULATING / NOT_BUILT` Master로 끝내고 final ranking을 만들지 않는다. survivor가 있으면 ACTIVE 상세분석을 근거로 사용하고 전체 웹조사를 처음부터 재실행하지 않는다. 순위를 materially 바꿀 최신/충돌/고영향 사실만 선택적으로 재검증한다. ACTIVE survivor만 기준으로 `지원 우선순위`와 `합격했을 때 입사 우선순위`를 별도로 만들고 최종등급·전체 비교표·기준별 BEST·위험/조건확인 회사를 만든다. 과거 Final 버전을 무한 append하지 않고 active current result는 한 벌만 남긴다. `# 최종 실전 요약본`, 그 다음 `# 마지막 1페이지 초압축본`을 생성하고 성공 시 `CURRENT`로 한다.

## Prompt 4 -> `POST_FINAL_ACCUMULATE`
`CURRENT` Master와 신규 회사 자료가 있을 때 실행한다. 기존 회사를 처음부터 재조사하지 않고 신규 회사/공고만 기존과 동일 깊이로 조사한다. 중복·동일회사 새 공고를 먼저 판단하고 기존 ID와 상세분석을 보존한다. 실제 신규 회사만 next ID를 사용한다. 추가 후 기존 전체 Final 결과는 full current company set을 대표하지 못하므로 `STALE_AFTER_NEW_COMPANY`로 변경하고 임시 global ranking을 만들지 않는다. latest complete Master와 Re-Integration용 NEXT ACTION/복붙 prompt를 제공한다.

## Prompt 5 -> `REVIEW_COMPLETE`
사용자가 실제 지원 후보 검토를 끝낸 뒤 explicit `@회사분석 검토완료`로만 실행한다. selector가 없으면 CURRENT의 전체 ACTIVE scope, C-ID selector가 있으면 지정 ACTIVE scope만 대상으로 하며, destructive compaction 전에 대상 미리보기와 사용자 승인을 받는다. REVIEWED는 회사 전체가 아니라 posting 단위다. 선택된 posting의 회사/공고 identity, URL 또는 explicit-none cue, fingerprint, 검토일, 당시 판단을 compact baseline에 남기고 긴 ACTIVE 상세분석을 제거한다. 기존 active final-result set은 제거하고 `ACCUMULATING / NOT_BUILT`로 저장한다. 동일 REVIEWED posting은 이후 후보에서 억제하지만 materially new posting은 같은 회사의 **동일 C-ID**로 다시 ACTIVE/UNREVIEWED 상태로 재활성화한다. 별도 long-form archive는 자동 생성하지 않는다.

정상 lifecycle은 `분석/누적 -> 최종정리 -> 사용자 실제 검토 -> 검토완료 -> 다음 탐색 사이클`이다.

## Cross-cutting invariants
- 자율 웹조사와 공식/외부자료 교차검증을 수행한다.
- workspace/repository sources의 사용자 근거를 사용하되 경험을 창작하거나 팀 기능을 개인 구현으로 승격하지 않는다.
- `[확인된 사실]`, `[합리적 추론]`, `[확인 필요]`를 구분한다.
- 고용형태 기본 선호와 출퇴근 기준을 Master에 보존한다.
- Golden 분석 항목은 floor이며 decision-changing 정보는 자율 확장한다.
- `@회사분석 사용법`은 HELP-only이며 deep analysis를 시작하지 않는다.
- 단순 `@회사분석`은 첨부와 Master 상태를 보고 내부 상태명을 요구하지 않고 operation을 자동 판별한다.
- 장시간 작업은 현재 agent/runtime의 안전한 continuation mechanism을 사용하며 별도 경쟁 continuity protocol을 만들지 않는다.
- 모든 의미 있는 완료는 complete NEXT ACTION을 제공한다.
- `@면접준비`의 면접교재/답변 책임을 흡수하지 않는다.
