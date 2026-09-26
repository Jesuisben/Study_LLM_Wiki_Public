# Canonical Master Contract

Canonical file: `회사분석_마스터.md`.

The Master is the cross-chat business source of truth. `CA-MASTER-1` remains a read-compatible legacy input for migration. Every newly created or migrated Canonical output after the review-complete lifecycle uses `CA-MASTER-2`. `CA-STANDARD-1` remains the deep-analysis floor for ACTIVE companies.

## CA-MASTER-2 control metadata
- `Master Schema: CA-MASTER-2`
- `Analysis Standard Version: CA-STANDARD-1`
- positive monotonically increasing `Master Revision`
- `문서 상태`
- `마지막 업데이트`
- `전체 등록 회사 수`
- `ACTIVE 회사 수`
- `REVIEWED 회사 수`
- `마지막 발급 회사 ID`
- `다음 회사 ID`
- `전체 최종비교 상태`
- `전체 최종비교 마지막 갱신 시점`

Persisted state pairs remain exactly `ACCUMULATING / NOT_BUILT`, `CURRENT / CURRENT`, and `STALE_AFTER_NEW_COMPANY / STALE_AFTER_NEW_COMPANY`.

## Stable company identity and sparse C-ID
C-ID is a permanent company identity key. Use canonical `C{n:03d}` tokens such as `C001`, `C105`. After migration to CA-MASTER-2:

- every issued C-ID remains bound to the same company identity;
- C-IDs are never compact-renumbered during accumulation, review completion, Final, or Re-Integration;
- historical gaps are valid;
- `마지막 발급 회사 ID` is the maximum ID ever allocated, even when that company is no longer ACTIVE;
- `다음 회사 ID` is exactly last-issued + 1;
- a materially new posting for an existing company reuses the same C-ID;
- a genuinely new company receives exactly the monotonic `다음 회사 ID`.

`CA-MASTER-1` keeps its legacy contiguous C-ID structural contract only while it is being read as legacy input. `@회사분석 검토완료` migrates approved scope to CA-MASTER-2 without renumbering the legacy identities.

## REVIEWED is posting-scoped
`REVIEWED` does not permanently exclude a company. It means a specific analyzed posting under that company identity has already been reviewed by the user.

- same company + same REVIEWED posting -> duplicate suppression; do not surface it as new ACTIVE work;
- same company + materially new posting -> reuse the existing C-ID and reactivate as ACTIVE/UNREVIEWED;
- new company -> allocate the monotonic next C-ID.

Materially-new judgment is not based on URL alone. Compare decision-relevant posting identity such as title/role, employment type, workplace, core duties, experience requirements, selection process, posting date/identifier, and canonical/direct URL when available.

## Required CA-MASTER-2 sections
1. Master Metadata
2. analysis purpose / operating rules
3. user company-selection criteria
4. `# REVIEWED BASELINE`
5. `# ACTIVE 회사 인덱스`
6. `# ACTIVE 회사별 상세분석`
7. optional active final-result set
8. `# NEXT ACTION`

## REVIEWED BASELINE compact record
The baseline is intentionally compact. Long-form historical archives are outside this Skill's responsibility. Each REVIEWED posting row preserves at least:

- C-ID
- canonical company name
- company identity/disambiguation cue
- reviewed posting title
- canonical/direct posting URL, or an explicit `NONE` cue when unavailable
- Posting Fingerprint containing enough decision-relevant identity to distinguish materially different postings
- reviewed date
- prior final judgment / concise decision summary
- `Posting Review State = REVIEWED`

The same C-ID may appear multiple times in REVIEWED history only for distinct posting identities/fingerprints. If that C-ID is also ACTIVE because of a materially new posting, the company identity must agree across REVIEWED and ACTIVE records.

## ACTIVE company index and detail
`# ACTIVE 회사 인덱스` uses the existing minimum columns: ID, company name, recruiting position, employment form, actual workplace, provisional/final rating, detailed-analysis status, and final-comparison reflection status.

Each ACTIVE C-ID appears exactly once in the ACTIVE index and exactly once as a deep-analysis company heading in `# ACTIVE 회사별 상세분석`. ACTIVE detail keeps the existing 19-item `CA-STANDARD-1` minimum floor. REVIEWED-only companies do not retain those long detail blocks in the Canonical Master.

A company with at least one current unreviewed posting counts as ACTIVE. A company with reviewed postings but no ACTIVE posting counts as REVIEWED-only. Therefore:

- `전체 등록 회사 수` = unique stable company identities present in REVIEWED baseline or ACTIVE registry;
- `ACTIVE 회사 수` = unique ACTIVE C-IDs;
- `REVIEWED 회사 수` = unique REVIEWED-only C-IDs.

## Candidate promotion and destructive review completion
The prior known-good Master remains authoritative until a candidate passes structural validation and the relevant transition validator. `@회사분석 검토완료` is explicit-only, requires preview + user approval before destructive compaction, and never creates a long-form archive automatically.

Full review completion without selectors requires a CURRENT Master. Partial review completion uses explicit ACTIVE C-ID selectors. Review completion removes the affected ACTIVE detail, compacts its posting into REVIEWED baseline, removes the old active final-result set, increments Master Revision, and persists `ACCUMULATING / NOT_BUILT` with final-comparison last-updated `NONE`.

## Accumulation preservation and reactivation
Normal accumulation preserves every existing stable C-ID binding. Existing REVIEWED-only companies may become ACTIVE again under the same C-ID when a materially new posting is found. Genuinely new companies consume monotonic next IDs. An identical REVIEWED posting must remain suppressed.

## Final / Re-Integration and freshness purge
Final/Re-Integration ranks **ACTIVE companies only**. REVIEWED baseline is never ranked merely because it exists.

Final Posting Freshness Purge verifies only the already-analyzed ACTIVE postings in scope; it does not discover or auto-add new postings. A confirmed closed/unavailable ACTIVE posting may leave the ACTIVE scope, but the stable company C-ID is never reassigned or renumbered. REVIEWED baseline remains untouched. A closed but never-reviewed posting may be represented as a compact non-REVIEWED historical disposition such as `CLOSED_OR_UNAVAILABLE` when needed; it must not be mislabeled `REVIEWED`.

If the purge leaves zero ACTIVE survivors, the Canonical candidate is valid as `ACCUMULATING / NOT_BUILT` with no active final-result set. `마지막 발급 회사 ID` and `다음 회사 ID` remain stable and are not reset merely because ACTIVE becomes empty.

## Active final-result marker contract
A `CURRENT` CA-MASTER-2 Master has exactly one mechanically identifiable active final-result set delimited by:

`<!-- CA-ACTIVE-FINAL-RESULT-SET:BEGIN -->`

`<!-- CA-ACTIVE-FINAL-RESULT-SET:END -->`

The active final set contains exactly these top-level sections and covers ACTIVE identities only:

- `# 전체 최종 비교`
- `# 지원 우선순위`
- `# 합격했을 때 입사 우선순위`
- `# 최종등급 및 회사 전체 반영 상태`
- `# 최종 실전 요약본`
- `# 마지막 1페이지 초압축본`

REVIEWED-only C-IDs must not be required or surfaced in ACTIVE rankings. Re-Integration replaces the active final set rather than appending another one. Non-CURRENT Masters must not claim an active final marker pair.

## Legacy CA-MASTER-1 compatibility
CA-MASTER-1 remains valid read-compatible input and retains its legacy contiguous-ID validation. It is not the canonical output schema for new lifecycle work. A review-complete migration preserves the existing C-ID bindings, derives last-issued/next-ID from the legacy sequence, moves the approved posting scope to REVIEWED baseline, removes old final sections, and emits CA-MASTER-2 only after validation passes.

## Validation
`scripts/validate_master_contract.py` is a structural/transition oracle only. It does not decide factual posting freshness or qualitative research truth; those remain evidence-review obligations.
