# Conversation Handoff Reference

## 1. Purpose

This Skill runs only after the user explicitly requests a handoff. Invocation means the user already decided to move the work. Do not evaluate whether handoff is necessary; begin with destination selection.

## 2. State model

```text
INVOKED -> DESTINATION_REQUIRED -> DESTINATION_SELECTED -> PREFLIGHT
-> APPROVAL_REQUIRED -> RUNNING -> CONTEXT_RECONSTRUCTION
-> FILE_TRANSFER_ANALYSIS -> PACKAGE_BUILD -> VALIDATION -> RELEASED
```

Destination selection and execution approval are separate states.

## 3. Destination selection

Offer three choices:
1. new conversation/session in the same workspace/context;
2. new conversation/session in a different workspace/context;
3. standalone conversation/session without shared workspace context.

For the same workspace/context, avoid duplicating shared sources that will remain available. For a different workspace/context or standalone destination, transfer required real source files when accessible. Never assume another workspace has the current workspace's sources.

## 4. Approval gate

After destination selection, reflect the selected destination and transfer consequence, then ask whether to proceed.

A pure affirmative reply enters RUNNING. A reply containing a new condition, file exclusion, naming request, destination change, question, or correction is mixed-content: incorporate it, update preflight state, and ask for approval again. An affirmative word inside a mixed reply is not final approval.

## 5. RUNNING no-pause contract

After pure approval, proceed without routine pauses. Resolve safe file inclusion, naming, ordering, deduplication, and minor ambiguity autonomously. Do not ask for optional checkpoints or `다음 단계로 갈까요?`.

A true blocker exists only when a usable handoff cannot be produced from accessible conversation state, files, sources, and tools. Finish all safe work before reporting a blocker.

## 6. Context reconstruction

Reconstruct continuation state, not a transcript summary. Preserve:
- original request and goal;
- active work target;
- confirmed requirements and decisions;
- newest changes/corrections;
- relevant workflow state;
- completed work;
- current/in-progress state;
- do-not-repeat decisions;
- remaining work;
- important source/file roles and authority;
- unresolved but non-blocking facts;
- exact next action.

Authority order:
1. newest direct user instruction;
2. directly accessible current source/file evidence;
3. approved decisions/design;
4. earlier unsuperseded user instructions;
5. assistant summaries as navigation only.

Prior assistant statements are not independent factual proof.

## 7. File transfer rule

Use:

`transfer = required for continuation ∩ not reliably available at destination ∩ accessible/transferable`

Include current-session-only files needed to resume, active artifacts, and source files the destination would otherwise lack.

Exclude files already reliably available at the destination, unrelated shared sources, obsolete superseded versions, duplicates, incidental screenshots, and ceremonial metadata files.

If an essential source is inaccessible, try other authoritative accessible copies first. Never fabricate it or claim a fully successful handoff when the destination cannot continue correctly.

## 8. Package contract

Default package:

```text
handoff.zip
├─ START_HERE.md
└─ only the real files that need to transfer
```

Keep the package flat unless directory structure is required to preserve meaning. Avoid extra metadata files unless the task truly needs them.

## 9. START_HERE.md contract

Use a compact form such as:

```markdown
# Conversation Handoff

HANDOFF_STATUS: COMPLETED
DESTINATION: SAME_CONTEXT | DIFFERENT_CONTEXT | STANDALONE
REPEAT_HANDOFF_DECISION: NO

## Original Request and Goal
## Active Work Target
## Confirmed Requirements and Decisions
## Latest Changes
## Important Sources and File Roles
## Completed Work
## Current State
## Do Not Repeat
## Remaining Work
## Exact Next Action
## Destination-Session Instructions
```

The destination instructions must say to read `START_HERE.md` first, treat it as continuation/navigation state, use original sources for factual verification, not redo the handoff decision or completed approvals/design, and begin at `Exact Next Action`.

## 10. Ready-to-copy bootstrap prompt

Provide one short complete copyable prompt. Semantic default:

```text
첨부한 `handoff.zip`의 `START_HERE.md`를 가장 먼저 읽고, 기록된 확정 상태와 자료 사용 지침을 그대로 이어받아 `Exact Next Action`부터 작업해 주세요. 이미 완료된 판단·승인·작업과 채팅 이전 판단은 반복하지 마세요.
```

Do not require the user to unzip the package, manually open `START_HERE.md`, copy its contents, or append a second instruction by hand.

## 11. Validation

Validate from the perspective of a fresh destination conversation/session with no memory of the source session.

### Context
- active task uniquely identifiable;
- newest changes preserved;
- superseded instructions excluded;
- completed and remaining stages distinct;
- exact next action executable.

### Files
- every required transferable file is present;
- same-context shared sources are not needlessly duplicated;
- file names and roles match package contents;
- obsolete/duplicate files excluded.

### Continuity
- destination can start without asking what was being done;
- it knows what not to repeat;
- it preserves completed approval/design gates;
- it knows which sources are authoritative;
- it does not recursively re-evaluate whether to hand off.

### UX
- `handoff.zip` is actually created when file creation is available;
- bootstrap prompt is short and complete;
- user need not manually reconstruct context.

Any correction invalidates the prior package candidate. Rebuild affected content and repeat the full validation.

## 12. Release

Successful release provides:
1. validated `handoff.zip`;
2. one short ready-to-copy prompt;
3. a brief note naming the selected destination and any material transfer limitation.

A handoff is successful only when a fresh destination conversation/session can resume from the exact next action using the package plus destination-available sources without requiring the user to restate the old conversation.
