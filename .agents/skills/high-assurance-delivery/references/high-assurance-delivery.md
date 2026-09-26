# High-Assurance Delivery Reference

This reference is the portable repository runtime contract for `high-assurance-delivery`.

## 1. Shared architecture

All three modes use one full Verification Core.

```text
고도화 제작 = Production Core -> Verification Core
고도화 수정 = Target Resolution -> Modification Core -> Verification Core
고도화 검증 = Target Resolution -> Contract Reconstruction -> Verification Core
```

There is no lighter verification path for creation or modification.

## 2. Activation and approval

This Skill is explicit-only. An explicit high-assurance request selects the mode but does not itself approve execution. Before substantive work:

1. identify the selected mode;
2. summarize the scope briefly;
3. ask one short approval question;
4. wait for a separate pure affirmative reply.

A mixed reply containing a new condition, correction, question, target change, or scope change is not execution approval. Apply the new condition, update pre-run state, and ask for approval again.

## 3. Target Resolution

`고도화 수정` and `고도화 검증` require a unique active target before workload Preflight or RUNNING.

Sufficient target evidence includes:
- an explicitly named current file/artifact/repository/result;
- a current attachment clearly referred to by the user;
- one unambiguous current-conversation referent such as `방금 만든 파일`;
- a validated handoff `ACTIVE_TARGET`;
- explicit selection among multiple candidates.

Past sessions, memory, recent files, workspace/repository sources, or search results may help reconstruct intent after target resolution, but they do not select the active target by themselves. If the target is ambiguous, ask one minimal target-identification question and do not enter RUNNING.

## 4. Preflight

Estimate the entire end-to-end workload, not merely the first edit or check.

For production include source reading, contract construction, creation, likely correction, full verification, and re-verification.

For modification include current-artifact analysis, contract confirmation, newest Change Request, blast-radius analysis, modification, full verification, and correction loops.

For verification include Contract Reconstruction, source comparison, factual checks, correction when permitted, full re-verification, independent re-verification, method/assumption audit, and adversarial final review.

If the current conversation/session is unsafe for the complete workflow, recommend an explicit handoff before substantive work. Do not silently invoke another Skill.

## 5. RUNNING no-pause contract

After approval and pre-run gates, routine ambiguities are resolved autonomously. Do not stop for routine A/B choices, minor wording preferences, optional checkpoints, or `계속할까요?` questions.

Only an irreconcilable, outcome-defining contradiction may require user clarification. Try to detect such blockers before RUNNING.

A direct user instruction requiring mid-work confirmation overrides this default.

## 6. Verification Contract

Before judging quality, reconstruct or confirm the artifact-specific contract. At minimum capture:
- user goal and audience;
- required deliverables and formats;
- authoritative sources and evidence hierarchy;
- approved design/structure;
- newest Change Requests;
- strict edit/review-only boundaries;
- factual and technical requirements;
- expected behavior/output;
- explicit exclusions;
- completion criteria.

Contract fidelity outranks generic best-practice optimization. Do not “improve” an artifact away from the user-approved purpose.

## 7. Production Core

For `고도화 제작`:
1. read the available authoritative sources;
2. construct the active Verification Contract;
3. produce a complete candidate rather than a partial fragment;
4. preserve required structure, terminology, evidence boundaries, and user constraints;
5. enter the shared Verification Core.

Do not call creation complete merely because a file exists.

## 8. Modification Core

For `고도화 수정`:
1. resolve the target;
2. read the current artifact and active contract;
3. isolate the newest Change Request;
4. identify direct and indirect blast radius;
5. make the smallest contract-correct change that fully satisfies the request;
6. inspect collateral areas affected by the change;
7. enter the full Verification Core.

Preserve non-conflicting prior requirements and accepted earlier changes. Do not silently revert previously approved work.

If the user limits the editable scope, respect it. Wider issues may be inspected and reported but must not be changed outside the allowed scope.

## 9. Contract Reconstruction for verification

For `고도화 검증`, do not trust prior completion claims. Reconstruct intent from current direct evidence:

1. newest explicit user instructions;
2. current original files/code/repository/configuration/official sources;
3. confirmed design and requirements for the same artifact;
4. earlier summaries only as navigation clues.

Separate verified facts from unresolved conflicts. Do not merge contradictory sources for convenience.

## 10. Shared Verification Core

Run the following as one convergence loop.

### A. Structural completeness
Check required files/sections/components, names, paths, schemas, ordering, links, references, and output shape.

### B. Content and contract fidelity
Check every requirement against the current artifact. Detect omissions, stale content, accidental rewrites, duplicated or conflicting material, and scope drift.

### C. Factual and technical correctness
Use the highest available direct authority. Distinguish direct evidence, inference, unverified assumptions, and legacy/stale material.

### D. Cross-artifact consistency
When multiple files or formats represent the same source of truth, verify semantic parity, version identity, and stale-derived-artifact status.

### E. Behavioral/runtime checks
Where executable behavior matters, run appropriate deterministic tests, static checks, validation scripts, render checks, or representative scenarios. A passing existence check is not a substitute for behavior verification.

### F. Blast-radius correction
Every correction invalidates the previous completion candidate. Identify what else the correction can affect and re-check those areas before the next full pass.

### G. Full re-verification
After any correction, re-run the complete applicable verification set from the current latest artifact. Do not verify only the edited line or file.

### H. Independent re-verification
Use a meaningfully different direction, method, evidence source, or review framing where possible. Examples: source-to-output vs output-to-source; deterministic validator vs semantic review; rendered view vs source structure.

### I. Verification-method audit
Ask whether the chosen checks could systematically miss the defect class. If yes, add a different check.

### J. Foundational-assumption audit
Challenge assumptions that, if wrong, would invalidate the whole result: active target, source authority, current version, environment, canonical file, ownership boundary, or intended audience.

### K. Adversarial final review
Try to break the completion claim. Search for the most plausible remaining failure: omitted requirement, stale source, unsupported assertion, broken link, partial conversion, inconsistent state, hidden dependency, collateral regression, generic optimization that violated the actual contract, unjustified expansion, lossy compression, or semantic drift.

A merely different but equally valid wording, structure, or style is not correction-worthy by itself.

### L. Change Justification & Semantic Preservation Gate
Before applying any candidate edit discovered during verification, classify it:

- `REQUIRED_CORRECTION` — a real contract violation, factual/source mismatch, missing requirement, contradiction, stale/broken reference, or other defect that harms correctness or required use. Apply it.
- `MATERIAL_IMPROVEMENT` — the artifact already satisfies the contract, but the edit produces a concrete, non-trivial improvement in an active contract quality dimension without damaging valid meaning, scope, evidence, or role. Apply only when the improvement is clear.
- `PREFERENCE_ONLY` — an equally valid alternative, stylistic preference, synonymous wording, non-material rearrangement, or change motivated only by wanting something different on another pass. Do not apply it.
- `UNRESOLVED` — evidence is insufficient to justify a change. Do not guess; isolate it if material.

For every applied change, use **minimum sufficient change**: the narrowest change that fully resolves the root cause and blast radius, not merely the smallest textual diff. Preserve unrelated valid content. Existing content is not protected merely because it is old: preserve valid semantics, not existing mistakes.

#### Semantic Scope & Density Preservation Guard

High assurance does not optimize length for its own sake. Unless the active contract requests a length/detail change, do not make the artifact longer or shorter merely because another pass is being performed.

Treat an expansion as `BLOAT` and do not apply it when it adds repetition, decorative background, unsupported detail, or extra explanation without improving contract coverage, factual accuracy, clarity, or actual usefulness. Necessary expansion remains allowed when it repairs a real omission or insufficient explanation.

Treat a compression as `LOSSY_COMPRESSION` and do not apply it when it removes unique requirements, claims, evidence, constraints, exceptions, causal/logical links, intended emphasis, or information required for the artifact to perform its role. Removing true redundancy is allowed when semantic coverage is preserved.

If `BLOAT` or `LOSSY_COMPRESSION` is already present in the current artifact because an earlier edit was applied, treat the resulting regression as a `REQUIRED_CORRECTION`, repair or roll it back with minimum sufficient change, and re-run the full verification loop.

After any material rewrite, expansion, or compression, compare semantic coverage before and after. Required claims, obligations, evidence, conditions, exceptions, logical relationships, emphasis, and section/document roles must remain intact unless the active contract or stronger evidence requires them to change.

`NO_CHANGE` is a valid verification outcome. Performing a fresh verification run does not itself create a duty to modify the artifact.

## 11. Convergence rule

Verification is not “three passes” or “one clean pass.” Continue until:
- the latest artifact satisfies the active Verification Contract;
- all correction-triggered blast-radius checks are current;
- a full fresh re-verification is clean;
- independent re-verification finds no correction-worthy defect;
- method and assumption audits reveal no missing critical check;
- adversarial final review finds no new correction-worthy issue;
- remaining candidate changes are not being promoted from `PREFERENCE_ONLY` or unsupported alternatives into fake defects;
- no unjustified `BLOAT`, `LOSSY_COMPRESSION`, or unexplained semantic/length drift remains;
- `NO_CHANGE` is accepted when fresh verification finds no justified change;
- inaccessible facts are explicitly separated as unverified.

A fixed pass count is never a completion criterion. Repeated verification under the same contract and evidence must not create unexplained style churn, semantic drift, or length drift.

## 12. Evidence authority and recency

Practical authority order:
1. newest explicit user instruction for current intent/scope/change;
2. direct current original evidence;
3. confirmed design/requirements for the same task;
4. indirect summaries or remembered context.

Recency is content-aware. A newly uploaded old document can still be stale. Inspect role, content date, branch/environment, and relationship to the current implementation.

## 13. Review-only and scope overrides

If the user says verification only / do not modify:
- run the full Verification Core;
- identify issues and evidence;
- do not modify the artifact.

If the user says only a specific part may change:
- edit only that scope;
- verify broader blast radius;
- report out-of-scope defects separately.

If the user disables high assurance for the current request, do not force it.

Actual intent outranks the nominal mode label.

## 14. Coexistence with other workflows

Do not require the user to remove another active planning/development workflow. Preserve already-completed design and approval state. Resolve genuinely required interactive gates before RUNNING when possible. During RUNNING, retain compatible testing/debugging/evidence practices without starting optional user-wait checkpoints.

## 15. Handoff and recovery

When the complete workflow cannot safely finish in the current conversation/session, use an explicit handoff. A handoff package should preserve:
- original request and goal;
- active target;
- confirmed requirements;
- current Verification Contract;
- newest Change Requests;
- authoritative source roles;
- completed work and checks;
- do-not-repeat decisions;
- remaining work;
- exact next action.

Handoff state is navigation state, not factual proof. The destination must still verify claims from authoritative sources when needed.

## 16. Final reporting

Final reporting is concise and evidence-oriented. Include:
- final artifact/result;
- major automatic corrections, or explicitly report `NO_CHANGE` when none were justified;
- major verification methods performed;
- main evidence/source categories;
- genuinely unverified items.

Do not expose private chain-of-thought or micro-edit logs.

Use a strong completion statement only when fresh evidence supports it. If inaccessible facts remain, describe the boundary instead of claiming absolute perfection.

## 17. Completion gate

Before any completion claim:
1. re-read the active Verification Contract;
2. verify the latest artifact, not an older candidate;
3. confirm every correction triggered blast-radius analysis and full re-verification;
4. confirm independent re-verification used a different direction/method/evidence where possible;
5. confirm verification-method audit;
6. confirm foundational-assumption audit;
7. confirm adversarial final review found no new correction-worthy issue and did not manufacture preference-only defects;
8. confirm applied edits introduced no unjustified `BLOAT`, `LOSSY_COMPRESSION`, or semantic-coverage regression;
9. confirm `NO_CHANGE` was allowed when no justified edit remained;
10. list genuinely unverified items;
11. ensure the report does not overstate certainty.
