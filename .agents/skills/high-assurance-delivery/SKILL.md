---
name: high-assurance-delivery
description: "Use only when the user explicitly requests 고도화 제작, 고도화 수정, or 고도화 검증 (or an equivalent explicit high-assurance mode); require a separate approval before substantive work, then preserve the artifact contract and run one convergence-grade Verification Core with blast-radius correction, full re-verification, independent checks, method/assumption audits, handoff/recovery guards, and adversarial final review. Do not auto-trigger from ordinary unprefixed requests."
metadata:
  author: "Repository owner"
  version: "1.2.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "quality, verification, production, modification, review, convergence, handoff, recovery"
---

# High-Assurance Delivery

## Overview

Deliver important artifacts through one shared convergence-grade Verification Core.

**REQUIRED REFERENCE:** Read [references/high-assurance-delivery.md](references/high-assurance-delivery.md) before proposing, preparing, or executing any high-assurance mode.

User-facing modes:

- `고도화 제작` = high-assurance creation + the full shared Verification Core.
- `고도화 수정` = contract-aware change + blast-radius analysis + the full shared Verification Core.
- `고도화 검증` = Contract Reconstruction + the full shared Verification Core.

There is only one full Verification Core. Production and modification never use a lighter substitute.

## Trigger and Approval

This Skill is explicit-only. Use it only when the user explicitly requests `고도화 제작`, `고도화 수정`, `고도화 검증`, or a clearly equivalent high-assurance mode. Ordinary unprefixed requests do not auto-trigger it.

Explicit activation selects the mode but is not execution approval. On the activation turn, show the selected mode, summarize the full scope in one short sentence, ask a short approval question, then stop. Do not begin target-body inspection, source reading, research, production, modification, or Verification Core until a subsequent pure affirmative reply.

If the mode is genuinely ambiguous, ask one short mode-clarification question before the approval gate. Actual user intent outranks the label.

## Coexistence with Other Workflows

- The user may invoke this Skill while another active planning/development workflow remains active. Never require them to remove it.
- Preserve already-completed brainstorming, design approval, or other finished workflow state. Do not restart completed design merely because another active planning/development workflow is present.
- Before RUNNING, identify any genuinely required user-interaction gates from active workflows and resolve them in PRE-RUN.
- During RUNNING, keep compatible non-interactive quality practices, but do not start optional workflows or checkpoints that wait for user input.
- User instructions outrank default Skill behavior.

## State Machine

Normal paths:

- `고도화 제작`: `MODE_SELECTED -> PREFLIGHT -> PRE-RUN -> RUNNING -> VERIFICATION -> CONVERGED -> FINAL_REPORT`
- `고도화 수정` / `고도화 검증`: `MODE_SELECTED -> TARGET_RESOLUTION -> PREFLIGHT -> PRE-RUN -> RUNNING -> VERIFICATION -> CONVERGED -> FINAL_REPORT`

Handoff path for modification/verification:

`MODE_SELECTED -> TARGET_RESOLUTION -> PREFLIGHT -> HANDOFF_PREPARATION -> POST_HANDOFF_PRE_EXECUTION -> PRE-RUN -> RUNNING`

### RUNNING hard rule

Once RUNNING begins, assume the user may leave the screen. Do not pause for routine permission, A/B choices resolvable from contract/evidence, mid-work review, `다음 단계로 갈까요?`, optional checkpoints, minor ambiguity, or unavailable non-critical evidence.

Instead, make the best contract-consistent decision, continue all work that can be completed, and isolate genuinely unverified items for the final report.

Only a direct, irreconcilable, outcome-defining contradiction may require user clarification, and the Skill must try to detect those before RUNNING.

## Target Resolution Guard

For `고도화 수정` and `고도화 검증`, resolve the active artifact target before workload Preflight or RUNNING. A target may be established by an explicit current user instruction, a current attachment clearly referred to by the user, an unambiguous current-conversation referent such as `방금 만든 파일`, or a handoff `ACTIVE_TARGET`.

Do not choose the active target merely because a past session, memory, workspace/repository source, recent file, or search result looks relevant. Those may help reconstruct intent only after the target is established. If no unique target is established, stay before RUNNING and ask one minimal target-identification question.

## Completion Guard

Do not declare completion after creation alone, after a fixed number of passes, or after one clean pass.

A result is eligible for final reporting only after the shared Verification Core in `references/high-assurance-delivery.md` converges and any genuinely unverifiable items are explicitly separated. A fresh verification run may correctly converge with `NO_CHANGE`; do not force preference-only rewrites, unjustified expansion, lossy compression, or semantic/length drift merely to show that verification happened. Real defects still require minimum sufficient correction and full re-verification.

## Read Next

Follow `references/high-assurance-delivery.md` for:

- full Preflight and handoff rules
- Verification Contract and Contract Reconstruction
- Production / Modification / Verification Core details
- evidence authority and conflict handling
- full convergence loop
- lifecycle/re-entry behavior
- final reporting contract
