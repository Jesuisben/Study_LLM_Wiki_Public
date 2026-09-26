# Semantic Equivalence Matrix

| Requirement | Golden behavior | Source owner | Acceptance |
|---|---|---|---|
| GR-N001 | explicit `@회사분석` operation | SKILL.md / workflow-routing | AC-16 |
| GR-N002 | HELP without analysis | SKILL.md / workflow-routing | AC-03 |
| GR-N003 | Canonical Master carrier | master-contract | AC-01, AC-02 |
| GR-N004 | C-ID stability | master-contract | AC-02, AC-07 |
| GR-N005 | duplicate before new ID | workflow-routing / research-evidence-policy | AC-07 |
| GR-N006 | no-URL autonomous identification | workflow-routing / research-evidence-policy | AC-08 |
| GR-N007 | deep analysis floor | analysis-standard | AC-01, AC-02 |
| GR-N008 | autonomous expansion research | analysis-standard | AC-01, AC-02, AC-11 |
| GR-N009 | fact/inference/unknown separation | research-evidence-policy | AC-13 |
| GR-N010 | no user-experience fabrication | research-evidence-policy | AC-14 |
| GR-N011 | ACCUMULATING no global final rank | workflow-routing | AC-01, AC-02 |
| GR-N012 | Final Integration | final-integration | AC-04 |
| GR-N013 | application priority | final-integration | AC-04, AC-06 |
| GR-N014 | offer/acceptance priority | final-integration | AC-04, AC-06 |
| GR-N015 | CURRENT after valid Final | final-integration / master-contract | AC-04 |
| GR-N016 | STALE after new company | workflow-routing / master-contract | AC-05 |
| GR-N017 | Re-Integration | final-integration | AC-06 |
| GR-N018 | one active current final set | final-integration | AC-06 |
| GR-N019 | final practical summary | final-integration | AC-04, AC-15 |
| GR-N020 | one-page compressed summary | final-integration | AC-04, AC-15 |
| GR-N021 | long-run bounded continuity | SKILL.md long-run continuation rule | AC-09, AC-10, AC-11 |
| GR-N022 | complete NEXT ACTION | completion-next-action | AC-12 |
| GR-N023 | user need not remember states | workflow-routing / completion-next-action | AC-16 |
| GR-N024 | `@면접준비` responsibility boundary | SKILL.md | AC-12 |
| GR-N025 | user decision profile preserved | user-decision-profile | AC-01, AC-02 |
| GR-N026 | preferred regular employment + probation | user-decision-profile / analysis-standard | AC-01, AC-02 |
| GR-N027 | realistic commute from carried origin | user-decision-profile / analysis-standard | AC-01, AC-02 |
| GR-N028 | same-company new posting relation | workflow-routing / master-contract | AC-07 |
| GR-N029 | existing detail preservation | master-contract | AC-02, AC-05 |
| GR-N030 | selective freshness in Final | research-evidence-policy / final-integration | AC-04, AC-06 |
| GR-N031 | final summary consistency | final-integration | AC-15 |
| GR-N032 | no temporary rank while stale accumulation | workflow-routing / final-integration | AC-05 |
| GR-N033 | complete artifact candidate before promotion | master-contract | AC-01, AC-02, AC-05 |
| GR-N034 | source conflict exposed, not blindly merged | research-evidence-policy | AC-08, AC-13 |
| GR-N035 | long-run replan preserves findings | runtime continuation rule / workflow-routing | AC-11 |
| GR-N036 | input-volume does not lower later-company depth | analysis-standard | AC-09 |
| GR-N037 | Final over all current companies | final-integration | AC-10 |
| GR-N038 | final verification before CURRENT promotion | master-contract / SKILL.md | AC-04, AC-06, AC-10 |
| GR-N039 | exact Canonical filename | master-contract | AC-01, AC-02, AC-12 |
| GR-N040 | explicit-only after portable repository adaptation | SKILL.md / repository portability contract | AC-16 |
| GR-N041 | attached PDF/image/spreadsheet/text/URL actual inspection, including needed spreadsheet sheets/tables | SKILL.md input inventory / golden-manual-workflow | AC-01, AC-02 |
| GR-N042 | CURRENT + repeated final intent + no material freshness/change -> CURRENT_STATUS_ONLY without needless Final/Re-Integration | workflow-routing / behavior evaluator | AC-16 (`ac16-current-final-no-change-positive`, `bf13-current-final-no-change-rerun`) |
| GR-N043 | CURRENT has exactly one structurally complete active final-result set covering every current C-ID | master-contract / final-integration / master validator | AC-04, AC-06 (master adversarial regression) |
| GR-N044 | posting-only summary is rejected specifically when external company research/deep-analysis floor is omitted | analysis-standard / behavior evaluator | AC-01 (`bf01-posting-only-summary`) |
| GR-N045 | later-company analysis depth is invariant independently of runtime continuation correctness | analysis-standard / behavior evaluator | AC-09 (`bf08-depth-collapse`, `bf14-long-run-segmentation-failure`) |
| GR-N046 | explicit-final Final Posting Freshness Purge checks only already-analyzed postings and performs no new-posting discovery/auto-add | final-integration / workflow-routing / behavior evaluator | AC-17 |
| GR-N047 | confirmed-closed removal semantics preserve ACTIVE companies and retain UNCERTAIN instead of auto-deleting; 0 survivors produce empty NOT_BUILT Master | final-integration / master-contract / behavior evaluator | AC-17 |
| GR-N048 | C-ID is a permanent stable company identity key; Final preserves sparse survivor IDs and never compact-renumbers | master-contract / final-integration / final-purge validator | AC-17, AC-23 |
| GR-N049 | explicit-only `@회사분석 검토완료` with preview + approval | SKILL.md / workflow-routing / review transition validator | AC-18, AC-19 |
| GR-N050 | REVIEWED state is posting-scoped and compact baseline replaces selected ACTIVE detail | master-contract / REVIEW_COMPLETE / review transition validator | AC-18, AC-19, AC-20 |
| GR-N051 | legacy CA-MASTER-1 is read-compatible migration input; revised output is CA-MASTER-2 | master-contract / master validator | AC-20 |
| GR-N052 | same REVIEWED posting is suppressed from future candidate resurfacing | workflow-routing / behavior evaluator | AC-21 |
| GR-N053 | materially new posting for a reviewed company reactivates under the same stable C-ID | workflow-routing / accumulation validator / behavior evaluator | AC-22 |
| GR-N054 | CA-MASTER-2 permits historical C-ID gaps and ACTIVE-only final rankings | master-contract / final-integration / master validator | AC-23 |
| GR-N055 | REVIEW_COMPLETE completion reports baseline/ACTIVE counts, ID allocation, promotion, and next-cycle paste-ready prompt | completion-next-action | AC-18, AC-19 |
