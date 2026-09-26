---
name: conversation-handoff
description: "Use only when the user explicitly requests transfer of an ongoing task or workflow into a new conversation, session, or workspace context; reconstruct state, transfer only necessary files, build a validated handoff package, and provide the exact next action without forcing the user to manually reconstruct context."
metadata:
  author: "Repository owner"
  version: "1.0.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "handoff, continuity, context, workflow, recovery"
---

# Conversation Handoff

## Overview

Transfer an explicitly requested ongoing conversation/workflow into a new conversation/session without making the user manually reconstruct context. The invocation itself means the user wants a handoff: **do not evaluate whether handoff is necessary**.

**REQUIRED REFERENCE:** Read [references/conversation-handoff.md](references/conversation-handoff.md) before executing this Skill.

## Invocation Contract

This Skill is explicit-only. Do not auto-trigger it merely because a conversation/session is long or context-heavy.

The state model is:

`INVOKED -> DESTINATION_REQUIRED -> DESTINATION_SELECTED -> PREFLIGHT -> APPROVAL_REQUIRED -> RUNNING -> CONTEXT_RECONSTRUCTION -> FILE_TRANSFER_ANALYSIS -> PACKAGE_BUILD -> VALIDATION -> RELEASED`

### Destination first

Ask the user to choose with a number:

1. new conversation/session in the **same workspace/context**
2. new conversation/session in a **different workspace/context**
3. new **standalone** conversation/session without shared workspace context

A destination selection is not execution approval. After the user chooses, restate the selected destination, explain the transfer consequence briefly, and ask whether to proceed.

If the reply contains any question, new condition, correction, or other substantive content, it is a **mixed-content** reply: answer/apply it, return to `APPROVAL_REQUIRED`, and ask again. Only a later **pure approval** such as `응`, `좋아`, `진행해`, `해줘`, or `그래` enters RUNNING.

## RUNNING Contract

After pure approval, state that the confirmed handoff will proceed, then do not pause for routine questions. Resolve file inclusion, naming, deduplication, context ordering, and other non-blocking ambiguities autonomously.

Build:

```text
handoff.zip
├─ START_HERE.md
└─ only the real files that need to transfer
```

`START_HERE.md` must preserve the confirmed task state, completed work, do-not-repeat steps, remaining work, source/file roles, and the **exact next action** for a fresh conversation/session.

## User Handoff UX

Provide one short **ready-to-copy** prompt in a platform-native editable/copyable output block when available. The user should only need to open the destination conversation/session, attach `handoff.zip`, and paste that prompt.

**Do not ask the user to unzip** the package, manually open `START_HERE.md`, select text, or append an extra instruction by hand.

## Completion Guard

Before release, validate the handoff as if the destination conversation/session has no memory of this conversation/session. It must be able to read `START_HERE.md`, use the transferred/available sources, **do not repeat** completed decisions or handoff setup, and continue from the exact next action.
