# Full-Vault Lint

## Whole-Vault Gates

1. Count knowledge pages separately from `wiki/index.md` and `wiki/log.md`.
2. Require actual knowledge pages, unique catalog registrations, and declared `Total pages` to agree.
3. Parse every knowledge-page frontmatter: required keys, allowed values, non-empty sources when required, and existing source paths.
4. Resolve path-qualified and basename-only Obsidian links; report both zero matches and ambiguous multiple matches.
5. Check type/directory agreement, duplicate titles, index omissions/duplicates, non-index inbound links for new pages, and orphan candidates.
6. Check headings, tables, unclosed fences, forbidden fence languages, and whitespace.
7. Treat a knowledge page over 200 lines as a split-review candidate, then judge its responsibility and readability rather than failing or splitting it automatically. Review `needs-review`, low-confidence pages, stale coverage, and actionable placeholders separately.
8. Scan for explicit credential assignments without reproducing values.
9. Separate current/in-progress raw notes from stale Wiki coverage.
10. Run task-scoped and repository-wide Git checks separately.

## False-Positive Controls

- Ignore headings and sample links inside backtick or tilde fences.
- Normalize `[[path\|label]]` before link resolution.
- An index-registered Meta page is not automatically orphaned.
- A Study Guide over 200 lines is not a split candidate merely because of length; its one-file completeness is intentional. Report only concrete navigation, duplication, or readability problems.
- Historical log quotations and policy examples are not current TODOs.
- Variable names, empty environment defaults, and placeholders are not secret values.
- Convenience links in index help text are not duplicate catalog entries.
- Do not retroactively fail untouched legacy pages for a new task-scoped body-source wording convention.

## Dirty Working Tree

Capture starting status and exact repository-wide `git diff --check` diagnostics. At the end:

1. compare global diagnostics to the baseline;
2. run scoped checks for task-owned tracked files;
3. check each new untracked file separately;
4. compare starting and ending path sets;
5. report scoped clean, global clean, and baseline-matched exceptions as different statements.

Never call a scoped result proof that the whole repository is clean.

## Reporting

Lead with the health verdict and measured counts. Separate confirmed errors, review queues, accepted exceptions, pending source work, changes made, and verification output.
