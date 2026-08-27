---
name: project-guide-authoring
description: "Create or revise a standalone, follow-along software project guide under wiki/guide with complete code, exact commands and paths, concise code explanations, verification steps, packaging or release instructions, and an implementation handoff. Use when a user wants to build a project personally from one Markdown guide or later asks another AI agent to implement from that guide."
metadata:
  author: "LLM Wiki contributors"
  version: "1.1.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "project-guide, tutorial, reproducibility, packaging, handoff"
---

# Project Guide Authoring

## Purpose

Produce one reproducible Markdown manual that a learner can follow from an empty directory to a verified deliverable. Keep this responsibility separate from a course-wide Study Guide and from a preserved question answer.

## Select the Operating Mode

- **Ordinary question or preserved answer:** use `.agents/skills/llm-wiki-vault/SKILL.md`; do not enter this Skill's authoring workflow merely because the answer contains code.
- **Guide authoring mode:** when creating or revising a standalone guide, follow the Repository Contract, Workflow, and Quality Gate below. Update the guide, index, and log as required.
- **Implementation mode:** when the user names or supplies an existing guide and asks for the actual program, treat that guide as the implementation specification. Read the guide and the target project's governing instructions, report material conflicts or stale steps, then implement and verify in the target project. Do not modify the guide, Wiki index, or Wiki log unless the user also requests a guide revision or the implementation necessarily changes the specification and the user approves that change.

## Repository Contract

1. Read `AGENTS.md`, `wiki/index.md`, and the newest relevant `wiki/log.md` entries before writing.
2. Store the guide at `wiki/guide/<stable-kebab-case-slug>.md` with `type: guide`.
3. Treat `wiki/guide/` as the home of build manuals. Do not place them in `wiki/queries/` or `wiki/study-guides/` merely because they answer a question or teach a subject.
4. Register every new guide in the `Project Guides` section of `wiki/index.md` and record the work in `wiki/log.md`.
5. Follow `.agents/skills/llm-wiki-vault/SKILL.md` for shared Wiki, provenance, link, Git, and raw-integrity rules.
6. Keep the skill and guide vendor-neutral. Do not require a particular AI product to understand or execute the document.

## Workflow

### 1. Freeze the Intended Outcome

State the target user, operating system or runtime, technology choice, distribution form, supported behavior, and explicit non-goals. Resolve choices that materially change the architecture before presenting one path as settled.

Preserve an exact destination path or filename already agreed with the user. Do not silently replace it with a newly invented slug.

Prefer one scoped MVP. Put optional extensions in a later section instead of silently expanding the build.

### 2. Inspect Direct Evidence

Inspect user-provided URLs, files, screenshots, or reference applications first. Use primary or official documentation for current platform, library, packaging, installer, and release claims. Record source URLs or repository paths in frontmatter and a source section.

Never copy a reference product's source code unless its license and the user's request permit it. Reproduce observed behavior with an original implementation.

### 3. Design Before Writing Code

Explain the selected architecture, major components, input and output flow, operating-system boundaries, permissions, and known compatibility limits. Include a compact file tree showing the finished project.

When multiple approaches are plausible, explain why the selected approach fits the user's constraints and briefly identify important alternatives that were rejected.

### 4. Write a Complete Follow-Along Guide

Include, in a usable order:

1. project goal, finished behavior, scope, and non-goals;
2. prerequisites with supported versions and verification commands;
3. final directory tree and the role of each file;
4. environment and project creation commands from an empty directory;
5. complete contents of every required source, test, configuration, build, and installer file;
6. a short explanation after each code block covering its role, important functions or sections, and why it is needed;
7. run, stop, restart, and development checks;
8. automated tests and manual verification cases with expected results;
9. build, packaging, install, upgrade, uninstall, and cleanup steps when applicable;
10. release and free-distribution steps when requested;
11. troubleshooting, limitations, security notes, and next improvements;
12. a final completion checklist.

Do not replace required code with ellipses, pseudo-code, “same as above,” or unexplained placeholders. Keep comments useful but do not overload copyable code with tutorial prose; place most explanation immediately after the block.

### 5. Make Commands and Paths Reproducible

- Name the shell for every command block.
- State the directory from which each command runs.
- Use paths consistent with the declared tree.
- Pin or constrain dependency versions when reproducibility needs it, and explain how to refresh them.
- Separate administrator-required steps from normal-user steps.
- Never embed credentials, machine-specific secrets, or private identifiers.

### 6. Verify the Guide, Not Just the Idea

Use the strongest safe validation available:

1. extract or recreate the documented file set in a task-owned test directory when practical;
2. run syntax, import, unit, integration, build, installer, and uninstall checks in proportion to the claims;
3. compare extracted code and commands with the guide so tested material and documented material do not drift;
4. test the user-visible behavior on the stated platform when available;
5. rerun relevant checks after corrections.

Label evidence precisely:

- **현재 실행 검증**: executed successfully in the current environment;
- **정적 검증**: parsed or inspected without running the full behavior;
- **공식 문서 확인**: supported by a cited primary document;
- **사용자 확인 필요**: cannot be exercised in the current environment;
- **예상 결과**: illustrative only, never evidence of success.

Do not claim that an executable, installer, global input hook, reboot behavior, or release works unless that exact layer was tested.

### 7. Preserve a Clean Handoff

End with an `AI 구현 인계` section that states:

- the guide is the implementation specification;
- the exact target project root and completion criteria;
- which decisions are fixed and which remain optional;
- which validation commands must pass;
- any steps that still require the user's target machine, operating-system environment, or account.

When later asked to implement from the guide, use implementation mode above. Reread the named guide, report material conflicts or stale instructions, and implement against it without silently rewriting the guide to match implementation drift.

## Quality Gate

- [ ] The file is under `wiki/guide/` and uses `type: guide`.
- [ ] A learner can start from an empty directory without hidden steps.
- [ ] Every required file has complete content and a concise explanation.
- [ ] Commands, paths, names, and versions are internally consistent.
- [ ] Architecture decisions and non-goals are explicit.
- [ ] Automated and manual verification cover the central behavior.
- [ ] Tested, statically checked, documented, and expected results are distinguished.
- [ ] Packaging, install, uninstall, and release are covered when in scope.
- [ ] Sources, `wiki/index.md`, and `wiki/log.md` are updated.
- [ ] Temporary artifacts and unrelated user changes follow `AGENTS.md`.
