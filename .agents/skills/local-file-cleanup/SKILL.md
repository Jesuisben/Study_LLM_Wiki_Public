---
name: local-file-cleanup
description: "Use when deleting, pruning, or consolidating local files and folders; discover exact targets, obtain required approval, protect unrelated changes, perform the narrow operation, and verify the result."
metadata:
  author: "LLM Wiki contributors"
  version: "1.0.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "cleanup, deletion, filesystem, safety"
---

# Local File Cleanup

## When to Use

Use for destructive or reorganizing filesystem cleanup, especially repeated folder names, date-based study material, Downloads/Desktop cleanup, or Git working trees with existing user changes.

## Workflow

1. **Resolve the exact base.** Confirm the path exists and identify platform/path syntax.
2. **Discover read-only.** Enumerate exact candidates without changing them. Record count, paths, type, and why each matches.
3. **Protect scope.** Separate task targets from pre-existing modified/untracked files and similar names outside the request.
4. **Present the delete/move set.** State action, exact targets or target class, risk, and verification method.
5. **Obtain approval when required.** Destructive deletion and behavior-changing moves must follow the active agent's approval policy.
6. **Recompute immediately before action.** Do not use a stale candidate list.
7. **Act narrowly.** Delete or move only exact recomputed targets; never delete the broad base as a shortcut.
8. **Verify.** Re-run the same scoped discovery, check remaining count, and inspect Git status when applicable.
9. **Report.** Lead with deleted/moved count, remaining count, base path, and preserved exceptions.

## Safety Rules

- Quote paths containing spaces, non-ASCII characters, parentheses, or shell metacharacters.
- Prefer a structured file API or a short cross-platform script over fragile shell text parsing.
- Do not follow symlinks or junctions across the approved root unless explicitly intended.
- Do not modify `raw/` in this repository unless an exact `AGENTS.md` exception and user request apply.
- If targets changed between discovery and action, stop and reconcile.
- Never bypass an approval mechanism that blocked the operation.

## Verification Checklist

- [ ] Base path and exact target class were confirmed.
- [ ] Discovery preceded action.
- [ ] Existing user changes and unrelated siblings were preserved.
- [ ] Approval requirements were satisfied.
- [ ] Targets were recomputed immediately before action.
- [ ] Post-action search confirms the expected remaining count.
- [ ] Final report lists action, count, scope, and exceptions.
