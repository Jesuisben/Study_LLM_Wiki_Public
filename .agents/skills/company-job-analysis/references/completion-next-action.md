# Completion and NEXT ACTION Contract

모든 의미 있는 완료 operation은 사용자가 다시 “그래서 이제 뭐 해야 해?”라고 물을 필요가 없도록 아래 항목을 **전부** 포함한다. 해당 항목이 없을 수 있는 경우에도 `없음` 또는 `필요 없음`이라고 명시한다.

## 사용자 수동 조치
최신 `회사분석_마스터.md`를 다운로드/보관해야 하는지, workspace/repository source 교체·업로드가 필요한지, 다음 채팅에 직접 첨부해야 하는지 명시한다. 회사분석 Skill 자체는 Library 등록/교체를 하지 않는다.

## 최신 Canonical
정확한 파일명 `회사분석_마스터.md`, 새 candidate가 final verification을 통과해 Canonical로 승격되었는지, 현재 document/final status가 `ACCUMULATING`, `CURRENT`, `STALE_AFTER_NEW_COMPANY` 중 무엇인지 사용자 친화 설명과 함께 제시한다.

## 다음 단계
정확히 다음 substantive operation을 제시한다: 신규 회사 누적, Final Integration, Re-Integration, 현재 상태 유지, 또는 면접 단계가 실제 다음 목표일 때 `@면접준비` 이관. 회사분석이 면접답변/교재를 직접 만들지는 않는다.

## 다음 새 채팅 필요 여부
현재 채팅에서 계속해도 되는지와 같은 workspace/context의 fresh conversation/session을 권장/필요로 하는지를 명시한다. 다량 회사 누적이나 큰 Final 작업은 최신 Master를 명시적으로 첨부한 fresh chat을 기본적으로 권장하되, 현재 agent/runtime의 active continuation 상태를 임의로 끊지 않는다.

## 다음에 첨부해야 할 파일
상태별로 명시한다.
- 누적: 최신 `회사분석_마스터.md` + 신규 회사 자료.
- Final/Re-Integration: 최신 `회사분석_마스터.md`만(새 결정자료가 있으면 함께).
- 첫 시작: 회사 자료만.
- 면접준비 handoff: 최신 Master의 대상 회사 요약/관련 회사자료와 `@면접준비`가 요구하는 입력.

## 다음 채팅 복붙 프롬프트
항상 한 개의 완전한 paste-ready prompt를 제공한다. 조각 문장이나 “위 내용 참고”처럼 이전 채팅 맥락 없이는 실행할 수 없는 prompt를 제공하지 않는다. 다음 operation과 첨부물, Canonical 의미, 기존 ID/분석 보존 여부, 원하는 결과를 자체적으로 설명해야 한다.

## Operation-aware examples
- `INITIAL_BUILD`/`ACCUMULATE` 완료: 현재 Master가 Canonical임을 명시하고 다음 신규 배치 누적용 prompt 제공.
- `FINAL_INTEGRATION` 완료: CURRENT임을 명시하고 이후 신규 회사가 생기면 CURRENT Master + 신규자료로 `@회사분석`을 호출하도록 안내.
- `POST_FINAL_ACCUMULATE` 완료: STALE임을 명시하고 다음 fresh chat에서 최신 Master로 `@회사분석 최종정리` Re-Integration prompt 제공.
- `RE_INTEGRATION` 완료: CURRENT 복귀와 향후 신규 회사 처리 prompt 제공.
- `CURRENT_STATUS_ONLY`: material work가 없었음을 명시하고 필요한 다음 action만 제공.
- `REVIEW_COMPLETE`: REVIEWED baseline posting 수, 남은 ACTIVE 회사 수, 마지막 발급/다음 C-ID, candidate의 Canonical 승격 여부를 명시한다. 동일 REVIEWED posting은 다시 노출하지 않고 materially new posting은 같은 C-ID로 재활성화한다는 다음-cycle 규칙을 적고, 신규 채용탐색/누적을 위한 paste-ready prompt를 한 개 제공한다.
- blocker: known-good Canonical을 보존하고 blocker 해소에 필요한 최소 자료/행동과 paste-ready continuation prompt를 제공한다.
