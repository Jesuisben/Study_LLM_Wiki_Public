---
name: llm-wiki-vault
description: "Use when operating this repository's Obsidian LLM Wiki: high-quality ingest, query, lint, update, study-guide work, provenance checks, and Git-backed raw/wiki hygiene."
metadata:
  author: "LLM Wiki contributors"
  version: "1.0.2"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "obsidian, wiki, ingest, lint, provenance, markdown"
---

# LLM Wiki Vault Operations

## Overview

This repository has two layers: user-owned source material under `raw/` and agent-maintained knowledge under `wiki/`. `AGENTS.md` is the authority. This skill supplies detailed procedures; it never overrides project rules.

The bare command `ingest` means the high-quality ingest defined by `AGENTS.md`, not keyword extraction or template filling.

## When to Use

Use this skill for:

- ingesting new or changed source material;
- answering from the Wiki and preserving durable answers;
- whole-vault or scoped lint/health checks;
- improving shallow pages;
- reconciling index, log, provenance, evidence, and Git state;
- determining what is complete, pending, excluded, or changed after ingest.

Do not use it for unrelated software repositories or generic Markdown editing.

## Authority and Boundaries

1. Read `AGENTS.md` first. If this skill conflicts with it, follow `AGENTS.md`.
2. Treat `raw/` as read-only unless `AGENTS.md` contains an explicit exception matching the exact user request.
3. Create and update knowledge only under the approved `wiki/` scope.
4. For write or preservation operations, register every new knowledge page in `wiki/index.md` and record the meaningful operation in `wiki/log.md`. Read-only lint and audit follow the explicit no-write exception in `AGENTS.md`.
5. Preserve dates, curriculum order, concrete source paths, and Obsidian wikilinks.
6. Do not inspect paths the user explicitly excluded. Exclusion covers content, metadata enumeration, hashing, search, and Git inspection when stated that broadly.
7. Never turn completion of one date or subject slice into a claim that the whole subject or Vault is complete.

## Start Checklist

1. Read `AGENTS.md`.
2. Read `wiki/index.md`.
3. Read the newest relevant entries in `wiki/log.md`.
4. Search existing Summary, Concept, Entity, Comparison, Query, Study Guide, Project Guide, and Meta pages.
5. Capture the starting Git status and repository-wide whitespace diagnostics before writing.
6. Freeze the exact target and exclusion scope.
7. Only then inspect target `raw/` material and attachments.

Completion criterion: the agent can state the target source units, excluded paths, existing related pages, initial Git exceptions, and expected output types.

## High-Quality Ingest

Load [references/high-quality-ingest.md](references/high-quality-ingest.md) for the complete quality gate.

At minimum:

1. Read every target source unit from start to finish.
2. Inspect every target attachment independently and classify its role.
3. Reconstruct why the topics were learned in that order.
4. Create one Summary per date/source unit when warranted.
5. Create or update durable Concepts and Entities only when they have independent retrieval value.
6. Create Comparisons or Queries only for recurring, durable confusion or reusable reasoning.
7. Distinguish theory, code written, embedded output, physical artifact, and current reproduction.
8. Add exact frontmatter sources and body provenance.
9. Update index and log before the final validation pass.
10. Repeat the content-and-structure validation loop until no new material error remains.

Do not declare completion after merely creating pages or passing one script.

## Query and Recall

1. Resolve relative dates such as yesterday or last Monday from the current local date before searching.
2. For date recall, use the corresponding dated `raw/KoreaICT/` class note as the first evidence source, even though the start checklist may already have opened the index for orientation. Git times, file times, and Wiki maintenance logs are not substitutes.
3. When the dated class note is absent, say so explicitly and point to the nearest previous or next class date or a related Summary. Do not invent learning content for the missing date.
4. For queries other than date recall, search `wiki/index.md` and related Wiki pages first, then use `raw/` when the compiled Wiki is insufficient.
5. Read `wiki/log.md` when chronology or recent maintenance matters, but never treat it as proof of what was learned on a date.
6. Point the answer to useful related Wiki pages with Obsidian links so the user can continue in the Vault.
7. Preserve a Query or Comparison only when the answer has durable reuse value.
8. If a page is created or materially changed, update index and log.

## Lint and Health Checks

Load [references/full-vault-lint.md](references/full-vault-lint.md) and [references/obsidian-wikilink-validation.md](references/obsidian-wikilink-validation.md).

Separate:

- actual structural/content errors;
- intentional review states;
- documented exceptions;
- current or excluded raw work;
- pre-existing repository diagnostics;
- regressions introduced by the current task.

A scoped clean result is not a repository-wide clean result.

Lint is read-only unless the user explicitly requests fixes or preservation. Only when preservation is requested, decide whether a durable report belongs under `wiki/_meta/` and record the operation in `wiki/log.md` even when no report page is created.

## Evidence and Raw Integrity

Load [references/evidence-and-raw-integrity.md](references/evidence-and-raw-integrity.md).

Use a deterministic target manifest when raw immutability is a completion claim. If the source changes concurrently, preserve the user change and report drift; do not claim byte-identical raw merely because the agent intended to write only under `wiki/`.

## Completion Report

Report, result first:

- exact processed and excluded source units;
- created and modified Wiki files;
- central learning flow and page-responsibility decisions;
- evidence boundaries and unresolved uncertainty;
- task-scoped validation results;
- repository-wide pre-existing exceptions;
- raw integrity result;
- whether commit or push was intentionally not performed.

## Common Pitfalls

1. Creating many shallow pages instead of improving existing responsibility owners.
2. Treating copied expected output, a save call, or a theory diagram as execution success.
3. Running a naïve wikilink parser and editing valid escaped aliases to satisfy it.
4. Counting every index prose link as a catalog registration.
5. Using current log entries as proof of source coverage.
6. Reopening an explicitly excluded path during a global search or Git check.
7. Running source code in a way that creates cache or output artifacts inside `raw/`.
8. Fixing unrelated user changes to make a repository-wide checker pass.

## Verification Checklist

- [ ] Project rules, index, log, and existing pages were read first.
- [ ] Exact target and exclusions were preserved.
- [ ] Every target source and attachment was inspected.
- [ ] Page types have distinct retrieval responsibilities.
- [ ] Claims match the strongest available evidence level.
- [ ] Frontmatter sources exist and body provenance is present on changed pages.
- [ ] Wikilinks resolve without escaped-alias false positives.
- [ ] New pages are cataloged and meaningfully linked.
- [ ] Actual pages, unique catalog entries, and `Total pages` agree.
- [ ] Tracked and untracked task-owned Markdown passed whitespace checks.
- [ ] Starting and ending raw/Git state was reconciled.
- [ ] For write or preservation work, index and log were written before the final rerun; read-only lint or audit left them untouched.
