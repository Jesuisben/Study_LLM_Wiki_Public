# Final Integration and Re-Integration Contract

## Entry
Final Integration 또는 Re-Integration은 유효한 Canonical Master와 사용자의 explicit final intent(`최종정리`, `전체 비교`, `회사 추가 다 끝났어` 등)가 있을 때만 시작한다. 누적 중이라는 이유만으로 전체 순위를 임의 확정하지 않는다.

## Research reuse and freshness
현재 ACTIVE 상세분석은 누적 근거로 사용하며 모든 회사를 처음부터 다시 웹조사하지 않는다. REVIEWED baseline은 중복 판정과 materially-new posting 재활성화용 historical identity로만 사용하고 현재 final ranking 대상에는 포함하지 않는다. 다만 최종 순위를 materially 바꿀 최근 구조조정, 인수합병/분사/매각, 사업 변화, 고용조건, 실제 근무지, 상위권 핵심정보, 충돌 사실, 고영향 미확인사항은 적절히 재검증한다.

## Final Posting Freshness Purge
`FINAL_INTEGRATION` 또는 `RE_INTEGRATION`에서 최종 비교를 만들기 전에 **Final Posting Freshness Purge**를 반드시 수행한다. 이 단계의 범위는 현재 valid Canonical Master의 **ACTIVE 영역에 이미 심층분석**되어 들어 있는 회사와 analyzed posting set뿐이다. REVIEWED baseline은 purge/ranking 대상이 아니며 그대로 보존한다. 최종정리 단계에서 신규 공고를 탐색하거나 자동 추가하지 않는다.

처리 순서는 다음과 같다.

1. 현재 valid Canonical Master의 ACTIVE 영역에 이미 심층분석된 posting set을 inventory한다. REVIEWED posting은 현재 후보 집합에서 제외한다.
2. 각 posting을 fresh evidence로 `ACTIVE`, `EXPIRED`, `CLOSED_OR_UNAVAILABLE`, `UNCERTAIN` 중 하나로 판정한다.
3. **신규 공고 discovery/auto-add를 하지 않는다.** 이 단계는 기존 분석 대상의 현재 지원 가능성만 검증한다.
4. `EXPIRED` 또는 `CLOSED_OR_UNAVAILABLE`로 확인된 posting은 current final 판단에서 제거한다.
5. 한 회사의 ACTIVE analyzed posting이 모두 confirmed closed라면 그 회사는 ACTIVE 후보 집합에서 빠진다. 단, 이미 존재하는 stable company C-ID와 REVIEWED/historical identity는 삭제하거나 다른 회사에 재사용하지 않는다.
6. `ACTIVE` posting이 하나라도 있으면 그 회사는 유지한다.
7. `ACTIVE`가 없더라도 `UNCERTAIN` posting이 하나 이상이면 자동 삭제하지 않고 회사를 유지하며 확인 필요로 표시한다. `UNCERTAIN`만으로 삭제 결정을 내리지 않는다.
8. survivor C-ID는 영구 stable company identity key로 그대로 유지한다. historical gap이 생겨도 허용하며 **절대 compact 재번호화하지 않는다**. 마지막 발급 회사 ID와 다음 회사 ID도 purge 때문에 되돌리거나 재사용하지 않는다.
9. survivor가 1개 이상이면 그 ACTIVE survivor set만으로 final comparison, 두 순위, 최종등급, summary를 생성한다. REVIEWED baseline은 current ranking/grade/reflection set에 포함하지 않는다.
10. ACTIVE survivor가 **0개**이면 REVIEWED baseline과 stable identity history는 보존한 채 Master를 `ACCUMULATING / NOT_BUILT`로 유지하고 active final-result set, 지원순위, 입사순위, 최종등급을 생성하지 않는다. 사용자에게 현재 지원 가능한 ACTIVE analyzed company가 0개라 최종 비교를 만들지 않았음을 명시한다.
11. transition/structural/semantic verification이 모두 성공한 candidate만 Canonical로 승격한다. 실패하면 prior known-good Canonical을 교체하지 않는다.

Python validator는 company-set transition과 C-ID 구조를 검증할 뿐 posting이 실제로 마감됐는지 웹에서 판정하지 않는다. `ACTIVE`/`EXPIRED`/`CLOSED_OR_UNAVAILABLE`/`UNCERTAIN` 판단은 evidence review의 책임이다.

## Two mandatory rankings
### 지원 우선순위
지금 어떤 회사부터 지원할지 결정한다. 회사 매력, 직무 적합도, 합격 가능성, 지원 기회비용, 공고 조건을 함께 본다.

### 합격했을 때 입사 우선순위
복수 합격/오퍼 상황에서 어디를 선택할지 결정한다. 실제 개발성장, 장기 경력가치, 고용안정, 회사 안정성, 장기근무 적합, 보상·복지, 출퇴근, 업무환경, 위험을 더 직접적으로 반영한다.

두 순위가 다르면 왜 다른지 설명한다. 하나의 undifferentiated ranking으로 합치지 않는다.

## Final grades
각 회사는 `적극 지원`, `지원 추천`, `조건부 지원`, `우선순위 낮음`, `비추천` 중 하나로 분류한다.

## Required final comparison
최종 비교표는 최소한 다음을 포함한다: 지원순위, 입사순위, 회사명, 직무, 실제 개발업무, 직무 적합도, 성장성, 2~3년 경력가치, 회사 안정성, 고용형태, 정규직+수습 적합도, 연봉/복지, 상주/파견, 출퇴근, 핵심 장점, 핵심 위험, 최종등급.

기준별 BEST도 필요에 따라 정리하되 억지로 서로 다른 회사를 뽑지 않는다. 조건 확인 시 순위가 크게 달라질 회사와 특히 위험한 회사를 분리한다.

## One-current-final invariant
Re-Integration에서 과거 Final 섹션 아래에 새 버전을 계속 덧붙이지 않는다. 현재 전체 회사 집합을 대표하는 유효한 최종결과는 **한 벌**만 존재해야 한다. 새 final set이 검증되면 이전 active final set을 교체/갱신한다.

## State transitions
- Final Integration/Re-Integration에서 Final Posting Freshness Purge 후 ACTIVE survivor가 1개 이상이고 final verification이 성공하면 document/final state `CURRENT`. REVIEWED baseline은 current ranking에서 제외한다.
- Final Posting Freshness Purge 후 ACTIVE survivor가 0개이면 REVIEWED baseline/stable identity history는 보존한 Master를 `ACCUMULATING / NOT_BUILT`로 남기며 active final-result set을 만들지 않는다.
- `CURRENT` + 신규 회사 -> 신규 회사만 분석하고 `STALE_AFTER_NEW_COMPANY`; 기존 global ranking을 현재값으로 제시하지 않고 임시 전체순위도 만들지 않는다.
- Re-Integration -> 전체 current 회사 집합을 재비교하고 active final set을 교체하여 성공 시 `CURRENT`.

## CURRENT condition
`CURRENT`는 모든 intended current ACTIVE company가 반영되고, ACTIVE 상세분석과 final set이 같은 회사 집합을 가리키며, REVIEWED baseline이 final ranking에서 제외되고, 두 순위, 최종등급, 전체 비교표, 실전 요약, 1페이지 요약이 서로 일관될 때만 허용한다.

## Final ending sections
Final document의 마지막 active 결과는 다음 순서로 끝난다.

# 최종 실전 요약본
반드시 포함: 전체 회사 수, 등급별 수, 가장 먼저 지원할 회사 TOP 우선순위, 합격 시 입사 우선 고려 TOP 우선순위, 전체 회사 초압축표, 등급별 그룹, 기준별 BEST, 조건 확인 시 순위가 크게 달라질 회사, 특히 조심할 회사, 실제 지원 순서.

# 마지막 1페이지 초압축본
반드시 포함: 가장 먼저 지원할 TOP 5~10, 합격 시 입사 고려 TOP 5, 괜찮은 후보, 조건 확인 필요, 우선순위 낮음, 비추천, 종합 1순위, 개발성장 1순위, 입사선택 1순위, 가장 큰 위험, 지금 가장 먼저 할 행동.

두 summary는 상세분석의 압축이어야 한다. 새로운 unsupported fact를 만들거나 상세평가와 모순시키지 않는다.

## Deterministic active-set emission
When Final Integration/Re-Integration is successfully built, the one active current result is written between `<!-- CA-ACTIVE-FINAL-RESULT-SET:BEGIN -->` and `<!-- CA-ACTIVE-FINAL-RESULT-SET:END -->`. The block contains `전체 최종 비교`, both mandatory priority sections, `최종등급 및 회사 전체 반영 상태`, `최종 실전 요약본`, and `마지막 1페이지 초압축본`. The final-grade/reflection section enumerates every current C-ID exactly once. Re-Integration replaces this block; it does not append a second active block.
