---
name: skill-lifecycle-management
description: "Use after a difficult reusable workflow is verified or when repository-local skills need creation, correction, deduplication, pinning, deprecation, archival, restoration, or deletion; prefer existing-skill updates and never change skill state silently."
metadata:
  author: "LLM Wiki contributors"
  version: "1.2.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "skills, lifecycle, curation, portability, safety"
---

# Skill Lifecycle Management

## Purpose

Turn verified reusable procedures into portable repository skills without creating skill sprawl. This is a policy/workflow, not a guarantee that every AI product supports background automation.

## Candidate Trigger

After a difficult or iterative task, evaluate a Skill candidate when:

- the workflow is likely to recur;
- a non-obvious failure and verified correction were discovered;
- the procedure changes future agent behavior;
- the result was actually exercised or otherwise verified;
- the knowledge is durable rather than temporary progress.

Do not create a Skill for task logs, stale identifiers, one-off outputs, unverified guesses, or generic advice.

## Create-or-Update Algorithm

1. Search active and archived Skills by name, description, trigger, and responsibility.
2. Prefer patching an existing responsibility owner.
3. Create a new Skill only when no existing Skill can own the procedure cleanly.
4. Obtain user confirmation before creating a new Skill unless a standing project policy explicitly authorizes it.
5. Use vendor-neutral instructions and repository-relative paths.
6. Put always-needed procedure in `SKILL.md`; move branch-specific detail to `references/`, executable checks to `scripts/`, reusable payloads to `templates/`, and media to `assets/`.
7. Keep `version` and `author` under the standard `metadata` mapping, then validate frontmatter, folder/name agreement, links, scripts, secret exposure, and overlap.
8. Update `.agents/skill-state.json` for lifecycle state changes. Do not create Git churn merely because a Skill was read or used.
9. Report every state-changing Skill operation. Mere use of a Skill requires no announcement.

## Management States

- `active` — available for normal selection.
- `stale` — review candidate; still active until a decision.
- `deprecated` — superseded; replacement is named.
- `archived` — moved outside `.agents/skills/` so native discovery stops.

`pinned` Skills cannot be automatically deprecated, archived, merged away, or deleted.

Only Skills marked as agent-managed in `.agents/skill-state.json` are eligible for automated lifecycle actions. User-owned or unknown-provenance Skills require explicit handling instructions.

## Archive Workflow

1. Confirm no active `AGENTS.md`, Skill, script, or template depends on the candidate.
2. Identify a replacement or explain why none is needed.
3. Create a recoverable backup or confirm Git recovery.
4. Present the archive reason, old path, new path, and verification plan.
5. Obtain approval required by the active environment and project policy.
6. The agent—not the user—moves:

```text
.agents/skills/<name>/
→ .agents/skill-archive/<name>/
```

7. Update routing and state records.
8. Verify the Skill is absent from active discovery and present in the archive.
9. Report the completed move.

## Restore Workflow

After approval when required, the agent moves the archived directory back to `.agents/skills/<name>/`, resolves name conflicts, updates state/routing, validates it, and reports restoration.

## Backup Lifecycle

1. Create a backup before archive, merge, or deletion only when Git or another verified recovery path is insufficient.
2. Keep the backup through the operation and its final validation. A `temporary` backup is not an automatically expiring backup.
3. If the operation fails, is partial, or remains unverified, retain the backup and report its path and recovery purpose. Do not ask to delete the only verified recovery copy.
4. After successful final validation, report the backup path, protected scope, and remaining recovery options, then ask the user whether to retain or delete it.
5. No response or no explicit deletion approval means retain the backup.
6. When the user approves deletion, the agent—not the user—deletes only the reported backup path, verifies that it is gone, and reports the result.
7. Never reuse a prior approval to delete a different backup or a broader backup directory.

## Deletion Boundary

Deletion means Skill-owned material only:

- the Skill directory;
- its `SKILL.md`;
- dedicated references, scripts, templates, and assets;
- obsolete lifecycle records and routing entries.

It never authorizes deletion of `raw/`, `wiki/`, application source, datasets, user documents, Git history, credentials, or unrelated files.

Before deletion:

1. prove zero active references;
2. preserve needed content in a replacement;
3. confirm backup or Git recovery;
4. show the exact delete set;
5. obtain explicit user approval;
6. delete narrowly;
7. verify and report.

Never delete automatically based on age or low use alone. Archive first.

## Reporting Rule

Do not report that a Skill was merely read or used. Do report every creation, content modification, merge, metadata/state change, pin/unpin, deprecation, archive, restoration, routing change, or deletion.

Use the formats in [references/change-reporting.md](references/change-reporting.md). A partial or failed operation must be reported as partial/failed, never as success.

## Portability and Validation

Load [references/lifecycle-policy.md](references/lifecycle-policy.md). Run:

```shell
python .agents/skills/skill-lifecycle-management/scripts/test_validate_skills.py
python .agents/skills/skill-lifecycle-management/scripts/validate_skills.py
```

after changing the validator, and run the validator after every Skill state-changing edit.

The scripts perform deterministic structure and state checks. Separately inspect script behavior and dependencies, credential exposure, responsibility overlap, and routing semantics; an `errors=0` result does not prove those judgment-based checks.

## Verification Checklist

- [ ] Reuse value and verification evidence exist.
- [ ] Existing and archived Skills were searched first.
- [ ] Update was preferred over unnecessary creation.
- [ ] Vendor-specific tools and transient context were removed.
- [ ] User-created and pinned Skills were protected.
- [ ] Archive/delete had recovery and reference checks.
- [ ] State-changing operations were reported; mere use was not.
- [ ] Validator passed after the final routing/state update.
