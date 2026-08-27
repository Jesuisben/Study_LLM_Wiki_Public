# Lifecycle Policy

## Sources of Truth

- `AGENTS.md`: always-on project authority and Skill routing.
- `.agents/skills/<name>/SKILL.md`: active procedures.
- `.agents/skill-state.json`: tracked lifecycle state and provenance.
- `.agents/skill-usage.local.json`: optional untracked telemetry; never required for correctness.
- `.agents/skill-archive/`: inactive recoverable Skills.
- `.agents/skill-backups/`: temporary local backups, excluded from Git.

## Portable Skill Frontmatter

- Follow the open Agent Skills specification: top-level keys are `name`, `description`, and the optional `license`, `compatibility`, `metadata`, and `allowed-tools`.
- Put repository lifecycle fields such as `author` and `version` under `metadata`; do not invent top-level keys for them.
- Keep metadata keys and values as strings. Metadata keys start with an ASCII letter or digit; remaining characters may use ASCII letters, digits, dot, hyphen, or underscore. Quote a key such as `"true"` when YAML would otherwise interpret it as a non-string value. Use a comma-separated string for tags rather than a YAML list.
- Use one-line YAML string scalars. Quote values that YAML could interpret as Boolean, null, numeric, or date values.
- Use an indented block mapping for `metadata`; this repository's dependency-free validator intentionally rejects flow mappings and multiline scalars even when another YAML parser accepts them.
- Keep `.agents/skill-state.json` `version` equal to the active or archived Skill's `metadata.version`.

## State Record

The tracked state file uses integer `schema_version: 1`. Every repository-managed active or archived Skill requires exactly one state record with non-empty `created_by`, a valid `state`, Boolean `pinned`, and string `version`. `last_verified`, when present, uses `YYYY-MM-DD`. An archived record must resolve to `.agents/skill-archive/<name>/SKILL.md` and must not remain active. A deprecated Skill must name an active or stale `replaced_by` Skill that remains selectable.

Canonical record shape:

```json
{
  "created_by": "agent",
  "state": "active",
  "pinned": false,
  "version": "1.0.0",
  "last_verified": "YYYY-MM-DD",
  "replaced_by": null
}
```

Do not modify tracked state merely because a Skill was read. Optional usage telemetry may record `use_count`, `last_used_at`, and `patch_count` locally without creating repository noise.

## Curation Rules

- Age or low usage creates a review candidate, not a delete decision.
- Patch a good owner rather than layering a new sibling.
- Merge only after preserving unique triggers, pitfalls, references, and consumers.
- Pinned and user-created Skills are protected.
- Archive before delete.
- Deletion always requires explicit user approval.
- Back up before archive, merge, or delete when Git recovery is insufficient.
- Any AI that lacks write/move capability must report the proposed operation rather than pretending it happened.

## Backup Retention and Cleanup

- `.agents/skill-backups/` is temporary in purpose and excluded from Git, but its contents do not expire or delete themselves.
- Keep a task-created backup until the operation and final validation have succeeded.
- If the operation fails, is partial, or is unverified, retain the backup and report its path and rollback purpose.
- After successful validation, report the exact backup path, protected scope, and remaining Git/archive recovery, then ask the user to choose retention or deletion.
- Silence or an ambiguous response means retain.
- Only explicit approval for that exact backup authorizes deletion. The agent performs the deletion, verifies absence, and reports it; the user does not manually remove the backup.
- Do not delete a parent backup directory when approval names only one operation-specific backup.

## Automatic vs Unapproved

The agent can perform file creation, edits, moves, archive, restore, and approved deletion. This removes manual filesystem work from the user. It does not bypass the current environment's approval policy.
