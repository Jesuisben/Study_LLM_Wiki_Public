# High-Quality Ingest

## Purpose

High-quality ingest must restore learning context later: what was learned, why it appeared then, how it was practiced, what was confusing, what evidence survives, and how it connects to earlier and later work.

## Source Pass

1. Freeze target paths and hard exclusions.
2. Inventory target notes, attachments, code, datasets, PDFs, screenshots, and generated artifacts.
3. Read dated notes in order and broad reviews afterward.
4. Inspect images by pixels, not filenames alone.
5. Parse code statically when useful; do not execute untrusted or side-effectful source merely to prove syntax.
6. Map every adopted claim to an exact source path.
7. Distinguish `KoreaICT class`, `PersonalStudy`, `PersonalProjects`, and `References` lineage in the page title, frontmatter sources, and body context. The title may use a natural label instead of the literal folder name, but it must not present personal study or project material as academy class evidence.
8. Reference relevant attachments through an Obsidian link or concrete repository path after inspecting them; do not infer an image's role from its filename alone.

## Shared Authoring Rules

- Reconstruct the source for learning, rather than copying headings or producing a keyword list.
- Do not end with placeholders such as “see the related summary” or “to be improved later.” Supply the actual example, reason for confusion, or next concept when the evidence supports it.
- Treat source markers such as `중요`, `추가 공부`, `????????`, and explicit questions as work to resolve. Explain them when possible; otherwise use `status: needs-review` or `confidence: low` and state what remains unknown.
- Prefer updating an existing responsibility owner over creating a duplicate page.
- Link each new ingest page to at least two related Wiki pages when the source provides meaningful connections; future-page links must be recorded as creation candidates. Do not add decorative links merely to meet a count.

## Page Decisions

### Summary

A Summary should include:

- date/source identity and curriculum position;
- one-line significance;
- previous→current→next learning flow;
- concrete practice, code path, data flow, or procedure;
- real confusing points and corrections;
- related Wiki pages;
- exact source provenance.

Do not summarize empty timetable headings as learning content.

### Concept

Create or update a Concept when the idea recurs or has independent retrieval value. Ground it in the user's actual class material. Include definition, importance, class example, common confusion, related dates, and earlier/later concepts.

### Entity

Use an Entity for a technology, tool, framework, library, or service with a meaningful learning history. Record first appearance, date-linked development, actual role in implementations, related Concepts/Comparisons, and project/interview framing.

### Comparison and Query

Create only when the distinction or reasoning is durable and independently useful. Do not create a page because two terms appear together once. A Comparison owns one clear axis. A Query preserves reusable synthesis, troubleshooting, or roadmap reasoning.

A Comparison should include a compact comparison view, when to choose each option, common confusion, related pages, and sources. Do not preserve a Query for a one-line term lookup; preserve multi-page synthesis, comparison, roadmap, troubleshooting, or interview-ready reasoning.

### Study Guide

A Study Guide is the one-file primary review text for one subject, not a link-only hub.

- Use one `type: study-guide` page per subject unless the user explicitly chooses another structure.
- Make the body understandable without opening Summary, Concept, Entity, or Comparison pages; those pages remain evidence and retrieval support.
- Include the complete learning order, core concepts, representative practice, common confusion, links to the next subject or project, and self-check questions.
- “Complete” means preserving learned topics and important boundaries in a reviewable flow, not copying every source sentence.
- Label a newly reconstructed short example as `복습용 재구성 예제`, do not present it as quoted class code or observed output, and syntax-check it when practical.
- Do not split a Study Guide merely because it exceeds 200 lines. Preserve one-file completeness and improve navigation with headings, tables, short examples, and checklists.
- Register a new Study Guide in the `Study Guides` section of `wiki/index.md` and record it in `wiki/log.md`.

## Evidence Ladder

Keep these levels separate:

1. theory or written procedure;
2. code/configuration written;
3. embedded text output or screenshot;
4. physical artifact tied to the claimed run;
5. current reproduction.

A higher level requires direct evidence. Code containing `fit`, `save`, `push`, or an API call does not prove success. A conceptual screenshot is not an execution log. A stale notebook output may not match current code.

## Fixed-Point Validation

After drafting:

1. check page responsibility and duplication;
2. compare representative and newly flagged claims against raw;
3. check frontmatter, exact sources, body provenance, links, index, and log;
4. inspect placeholders, overclaims, missing confusion sections, and weak previous/next flow;
5. fix real errors;
6. rerun the whole affected scope;
7. repeat until no new material issue appears.

If a final rerun cannot be completed, report the ingest as unconfirmed rather than complete.

When an existing registered page changes materially, update its one-line description in `wiki/index.md`. Each ingest log entry must name the created or modified files and summarize the core changes.
