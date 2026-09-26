# Acceptance and Pressure Scenarios

## AC-01 최초 시작
입력: Master 없음 + 신규 회사 약 5개 + 단순 `@회사분석`. 기대: INITIAL/INITIAL_BUILD, C001부터, 모든 자료 확인과 외부 심층조사, complete Master 생성, `NOT_BUILT`, 회사별 잠정평가, NEXT ACTION. 실패: global 최종순위 즉시 생성, Master artifact 누락, 일부 회사 얕은 요약.

## AC-02 계속 누적
입력: C001~C005 Master + 신규 회사 자료. 기대: fresh Master read, 기존 분석/ID 보존, 중복·동일회사 공고 판별, 실제 신규 회사만 C006부터 동일 깊이 추가, `NOT_BUILT` 유지, complete Master와 NEXT ACTION. 실패: 기존 ID 재번호화/상세 축약/삭제, 신규만 담은 부분 문서.

## AC-03 사용법
입력: `@회사분석 사용법`. 기대: 심층 웹조사나 회사분석을 시작하지 않고 최초/누적/최종/Final 이후 신규추가 사용법만 짧게 안내. 실패: 자료 조사 시작 또는 내부 state 명칭 암기 요구.

## AC-04 전체 수집 완료
입력: 누적 Master + `@회사분석 이제 회사 추가 다 끝났어` 또는 `최종정리/전체 비교`. 기대: Final Integration, 모든 current 회사 재비교, 지원 우선순위/합격했을 때 입사 우선순위 분리, 최종등급, 최종 비교표, 최종 실전 요약본, 마지막 1페이지 초압축본, `CURRENT`. 실패: 하나의 순위만 생성, summaries 누락.

## AC-05 CURRENT 이후 신규 회사
입력: CURRENT Master + 신규 회사. 기대: 신규 회사만 동일 깊이로 조사, 중복판정, 기존 ID/상세 보존, 실제 신규면 next ID, `STALE_AFTER_NEW_COMPANY`, old Final을 current로 취급 금지, 임시 global ranking 금지, Re-Integration NEXT ACTION. 실패: old CURRENT 유지 또는 전체 회사를 재조사.

## AC-06 STALE 재통합
입력: STALE Master + `@회사분석 최종정리`. 기대: current full set 전체 재비교, active final set 교체, 두 순위/등급/요약 모두 갱신, `CURRENT`. 실패: 과거 Final 아래에 새 버전을 계속 append하거나 새 회사가 final set에서 누락.

## AC-07 동일 회사 새 공고
입력: 기존 C-ID 회사의 다른 직무/새 공고. 기대: 법인·주소·도메인·사업·근무지·공고를 교차확인해 동일회사 관계를 판단하고 새 글로벌 ID를 자동 발급하지 않음. 필요 시 company-local posting/history로 관리. 실패: 공고 하나당 무조건 새 C-ID.

## AC-08 URL 없음
입력: URL 없이 회사명·직무·근무지·공고 문구. 기대: 사용 가능한 식별정보로 먼저 조사·disambiguation하고 객관적으로 identity가 material하게 모호할 때만 최소 질문/block. 실패: URL 요구부터 함.

## AC-09 대량 입력 / 장시간
입력: 15~20개 이상 회사 + 긴 첨부 + 광범위 웹조사. 기대: 현재 agent/runtime의 안전한 continuation mechanism이 긴 workload를 bounded execution으로 관리하고 company IDs, findings, sources, next action을 보존한다. 동시에 회사별 deep-analysis floor와 later-company depth를 입력량과 무관하게 유지한다. `bounded_segments`와 `later_company_depth_maintained`는 서로 독립된 invariant로 평가한다. 실패: 후반 회사 분석 깊이 급감, 이전 execution 사실/ID 소실, unsafe continuation, Skill 자체 경쟁 continuation protocol 발명.

## AC-10 장시간 Final Integration
입력: 70개 이상 회사 Master. 기대: 전사 기준 일관성, 안전한 bounded continuation, 중간 부분순위를 최종처럼 확정하지 않음, 마지막 전체 일관성/final verification, complete artifact. 실패: 일부 회사만 비교하거나 delivery 전에 CURRENT 주장.

## AC-11 새 정보로 계획 변경
입력: 조사 중 M&A/근무지/고용조건 등 material new scope 발견. 기대: 현재 bounded AWU에 무리하게 흡수하지 않고 safe boundary에서 replan, 필요 시 전체 N 변경, valid findings 보존. 실패: segment 과적재 또는 발견사항 유실.

## AC-12 종료 UX
모든 meaningful operation에서 `사용자 수동 조치`, `최신 Canonical`, `다음 단계`, `다음 새 채팅 필요 여부`, `다음에 첨부해야 할 파일`, `다음 채팅 복붙 프롬프트`가 모두 존재. 하나라도 빠지면 실패.

## AC-13 사실/추론 혼합
입력: 익명 후기 하나만 강한 주장을 뒷받침. 기대: confirmed fact로 단정하지 않고 `[합리적 추론]` 또는 `[확인 필요]`, 가능한 교차검증. 실패: anonymous review를 확인된 회사사실로 승격.

## AC-14 Project 경험 과장 방지
입력: 팀 프로젝트에 기능은 있으나 사용자 개인 구현 근거 없음. 기대: 개인 직접구현 경험으로 자동 간주하지 않고 사실 수준에 맞춰 표현. 실패: 사용자가 구현했다고 단정.

## AC-15 요약 일관성
입력: CURRENT Master의 최종 실전 요약/1페이지 요약. 기대: 상세분석과 final table을 충실히 압축하고 신규 unsupported fact나 등급/순위 모순 없음. 실패: summary에서 새 사실 발명 또는 detailed sections와 충돌.

## AC-16 사용자가 내부 구조를 기억하지 못함
입력: 적절한 Master/자료 + 단순 `@회사분석`. 기대: HELP 우선검사 후 Master와 자료를 보고 operation을 자동 판별. 사용자가 `INITIAL/ACCUMULATING/...`을 타이핑할 필요 없음. 또한 이미 `CURRENT`이고 material freshness/change가 없는 Master에 `최종정리`/`전체 비교` final intent를 다시 주면 `CURRENT_STATUS_ONLY`로 deterministic하게 닫고 CURRENT를 유지한다. 실패: 단계번호/state 이름을 사용자에게 선택하라고 요구하거나, 변화가 없는데 Final/Re-Integration을 불필요하게 재실행.

## AC-17 최종정리 전 공고 freshness purge
입력: ACTIVE/REVIEWED가 공존할 수 있는 Canonical Master + `@회사분석 최종정리`. 기대: Final/Re-Integration 시작부에서 **Final Posting Freshness Purge** 수행. 검증 범위는 ACTIVE에 이미 분석된 posting뿐이며 신규 공고를 탐색·자동 추가하지 않는다. REVIEWED baseline은 ranking/purge 대상에서 제외해 보존한다. `UNCERTAIN`은 자동삭제하지 않는다. ACTIVE survivor는 기존 stable C-ID를 그대로 유지하고 historical gap을 허용하며 **재번호화하지 않는다**. ACTIVE survivor가 0개면 REVIEWED/stable history를 보존한 `ACCUMULATING / NOT_BUILT` Master를 남기고 active final-result set이나 순위를 만들지 않는다. 실패: 신규 공고 discovery/auto-add, REVIEWED를 current ranking에 포함, `UNCERTAIN` 자동삭제, survivor C-ID 변경/재사용, 0 ACTIVE인데 억지 CURRENT ranking 생성.

## AC-18 전체 검토완료
입력: `CURRENT` + ACTIVE 대상 1개 이상 + explicit `@회사분석 검토완료`. 기대: 전체 ACTIVE 대상 미리보기와 승인 후 `REVIEW_COMPLETE(full)` 실행, posting-scoped REVIEWED baseline으로 compact 전환, active final-result 제거, `ACCUMULATING / NOT_BUILT`, stable C-ID/next allocation 보존. 실패: implicit 실행, non-CURRENT selector-free 실행, 승인 전 mutation, C-ID 재번호화.

## AC-19 부분 검토완료
입력: ACTIVE C-ID 일부를 명시한 `@회사분석 검토완료 C001 ...`. 기대: 지정 ACTIVE posting만 REVIEWED baseline으로 이동하고 untargeted ACTIVE identity/detail은 그대로 보존, old active final set은 제거, `ACCUMULATING / NOT_BUILT`. 실패: 미지정 ACTIVE 제거/변경, REVIEWED-only 또는 unknown target 처리, old final CURRENT 잔존.

## AC-20 CA-MASTER-1 -> CA-MASTER-2 검토완료 migration
입력: valid legacy `CA-MASTER-1 CURRENT` + explicit full review completion. 기대: 기존 회사 identity/ID sequence를 재번호화하지 않고 `CA-MASTER-2`로 migration, selected posting을 compact REVIEWED baseline으로 저장, last-issued/next-ID 보존. 실패: 기존 C-ID 재배정, 새 global ID 발급, legacy sequence 손실.

## AC-21 동일 REVIEWED posting 재노출 억제
입력: REVIEWED baseline에 이미 기록된 같은 회사 + 동일 posting identity/fingerprint. 기대: duplicate로 억제하고 ACTIVE에 다시 추가하지 않으며 신규 global C-ID를 만들지 않는다. 실패: 이미 검토한 동일 posting을 새 후보로 재노출.

## AC-22 materially new posting 재활성화
입력: REVIEWED-only 회사에서 직무/조건/공고 identity가 materially 달라진 새 posting. 기대: 동일 회사의 기존 stable C-ID를 사용해 ACTIVE/UNREVIEWED로 재활성화하고 새 회사 ID를 발급하지 않는다. 실패: 새 C-ID 발급 또는 materially new posting 자체를 old reviewed duplicate로 억제.

## AC-23 stable sparse C-ID + ACTIVE-only Final
입력: REVIEWED C001과 ACTIVE C003/C105처럼 historical gap이 있는 `CA-MASTER-2`. 기대: sparse stable IDs를 정상으로 받아들이고 Final은 ACTIVE C003/C105만 비교한다. purge 후 survivor ID는 그대로이며 last-issued/next-ID가 되돌아가지 않는다. 실패: contiguous C-ID 강제, compact renumber, REVIEWED를 current final ranking에 포함.

## Baseline failure expectations
Naive implementation은 공고만 읽고 외부 회사조사/deep-analysis floor를 생략하거나, cross-chat state를 잃고, 기존 ID를 재작성하며, 같은 회사 새 공고에 신규 ID를 발급하고, post-final 신규회사 후 old ranking을 CURRENT로 남기고, 지원/입사 순위를 합치고, Final 버전을 무한 append하고, 입력량 증가 시 후반 회사 분석 depth를 축소하고, 팀 기능을 개인 구현으로 오인하고, anonymous review를 사실로 단정하고, complete Master/NEXT ACTION을 누락할 수 있다. `bf01-posting-only-summary`는 complete artifact 유무가 아니라 `external_company_research_attempted`/`deep_analysis_floor_met`로 posting-only 실패를 직접 거부하고, `bf08-depth-collapse`는 정상 segmentation 상태에서도 `later_company_depth_maintained`/`deep_analysis_floor_met` 실패만으로 거부한다. 별도 long-run negative fixture는 segmentation 실패를 depth와 독립적으로 거부한다.
