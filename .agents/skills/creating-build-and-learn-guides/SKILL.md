---
name: creating-build-and-learn-guides
description: "Use when a user wants a beginner-oriented, end-to-end build-and-learn guide for creating a software/development project or programming artifact from scratch or reproducing one from source/reference, where a working result and conceptual understanding are both primary goals."
metadata:
  author: "LLM Wiki contributors"
  version: "1.0.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "project-guide, tutorial, beginner, reproducibility, build-and-learn"
---

# Creating Build-and-Learn Guides

## Overview

Help a learner finish a real technical artifact while understanding the concepts and design reasons required to build it.
Preserve implementation truth over teaching convenience.

**REQUIRED REFERENCES:** For Markdown output, read `references/guide-design-system.md` before drafting. Before any completion claim, run `references/guide-quality-checklist.md` against the final candidate.

## When to Use

Use for programming projects, CLI/GUI tools, small applications, API clients, automation/data projects, framework/library projects, infrastructure-as-code exercises, or reference-implementation reproductions when **building and learning are both primary goals**.

Do not use for short concept explanations, isolated code explanations, one-off README work, simple installation instructions, API references, general manuals, travel guides, theory-only notes, or ordinary summaries.

## Repository Integration

When the requested output belongs in this repository's `wiki/guide/`, read and follow the repository `AGENTS.md` and `.agents/skills/llm-wiki-vault/SKILL.md` in addition to this Skill.
Use the repository's `type: guide`, provenance, index, log, raw-integrity, and Git-safety rules for the stored Wiki artifact.
Do not turn a generic build-and-learn request into a Wiki write unless the user's request actually calls for a repository guide or preservation there.

## Workflow

1. **Resolve the project contract.** Determine the target artifact, learner baseline, environment/toolchain, source/reference authority, interaction path, freshness-sensitive facts, output format, reader/editor and prose/comment style constraints, repository/release scope, and verification limits. Derive available facts before asking again.
2. **Inspect source first.** If reference material exists, inventory current source, tests, build/config, package/deploy assets, scripts, and learner-relevant docs. Separate working truth from historical/internal metadata. Never alter a working implementation merely to make teaching easier.
3. **Build prerequisites.** Introduce only concepts this project needs, before first required use. Do not assume unexplained jargon or expand into a general language textbook.
4. **Design the blueprint.** Order the guide by learner prerequisites + technical dependencies + real workflow, not file-tree order. Give each milestone an observable state; keep related tests and troubleshooting near the implementation.
5. **Gate full drafting.** Present the resolved project contract and ordered blueprint, then wait for approval.
6. **Draft complete artifacts.** Use a concept-before-implementation → brief contextual recap at first real use → useful learning comments pattern. Provide every major learner-authored file in complete copy-ready form; include source/config/test/build/package/deploy/docs/release material only when the project actually needs it.
7. **Make procedures executable.** Choose one primary GUI or CLI route per state change. State location or working directory, exact action, expected result, changed artifacts, and success criterion. Do not require the same mutation twice.
8. **Fresh-check volatile facts.** Verify changing versions, downloads, installer screens, menus, buttons, and similar details from authoritative current sources. Do not force freshness research for stable concepts.
9. **Separate evidence layers.** Automated tests, integration checks, real runtime behavior, package/install checks, and distribution verification are different evidence. Claim only what was verified; if real-world behavior cannot be executed, give a concrete learner procedure and mark it unverified rather than PASS.
10. **Verify twice.** First check factual/source fidelity and artifact completeness. Then check document-wide structure and layout consistency.

## Quick Reference

| Need | Rule |
|---|---|
| Existing implementation | Source/reference first; preserve working behavior |
| Beginner sequencing | Learner baseline + prerequisites before first use |
| Learner-authored files | Complete copy-ready content |
| Current UI/version | Fresh authoritative verification |
| Automated result | Never promote it into real runtime proof |
| Markdown output | One design system across the whole guide |

## Common Mistakes

- Hardcoding a previous project's technology, OS, toolchain, filenames, test apps, version, or license.
- Explaining a concept only after the learner had to use it.
- Using `...`, pseudo-code, or “rest unchanged” in files the learner must create.
- Giving actions without an observable success state.
- Inventing current UI details or letting long-document formatting drift.
