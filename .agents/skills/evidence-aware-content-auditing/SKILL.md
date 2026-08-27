---
name: evidence-aware-content-auditing
description: "Use for read-only forensic audits of learning archives and mixed notes, code, data, PDFs, images, notebooks, and outputs; reconstruct chronology and distinguish execution proof from plans or examples without exposing sensitive values."
metadata:
  author: "LLM Wiki contributors"
  version: "1.0.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "audit, evidence, provenance, read-only, learning-archive"
---

# Evidence-Aware Content Auditing

## Core Principle

Audit what the collection proves, not merely what it describes.

Keep these categories separate:

1. physical artifact — a source or claimed output exists and can be inspected;
2. embedded evidence — a note contains output, traceback, screenshot, or table;
3. implementation evidence — code/configuration was written;
4. intention or teaching material — a topic, expected result, or planned filename is described;
5. current reproduction — the present environment independently reproduced the result.

Use the strongest level actually supported. Load [references/learning-archive-evidence-rubric.md](references/learning-archive-evidence-rubric.md) for the compact rubric.

## When to Use

Use for comprehensive read-only audits of study archives, documentation collections, raw Wiki folders, or mixed artifacts. Do not use when the user has asked to modify or ingest content; use the appropriate editing workflow instead.

## Workflow

1. **Freeze scope.** Resolve allowed roots and hard exclusions before traversal.
2. **Inventory.** Reconcile file counts, extensions, sizes, zero-byte files, duplicates, and directory roles.
3. **Reconstruct chronology.** Read dated primary notes first and broad reviews afterward.
4. **Inspect by artifact class.** Use safe static methods for Markdown, source, tables, images, PDFs, notebooks, bytecode, and generated media.
5. **Find execution chains.** Look for failure→diagnosis→correction→successful rerun/artifact.
6. **Find contradictions and gaps.** Compare claims, code, outputs, filenames, and physical files.
7. **Protect sensitive data.** Report categories and locations without reproducing values.
8. **Close read-only integrity.** Verify no task-owned write occurred in the audited scope.

## Hard Exclusions

When a sibling date or subtree is forbidden:

- construct explicit allowlisted paths;
- do not recursively enumerate their common parent;
- do not search, hash, diff, or inspect metadata across the exclusion boundary;
- document which whole-tree checks were intentionally omitted.

## Safe Inspection

- Parse source syntax without importing or running side-effectful code.
- Inspect CSV encoding, physical/logical rows, width, headers, raggedness, and role without printing records unnecessarily.
- Aggregate large image datasets programmatically and pixel-inspect only declared attachments or disclosed samples.
- Treat PDFs as source material, not learner execution evidence.
- Treat `.pyc` as limited compile/import evidence, not test success.
- Treat notebook outputs as potentially stale until correlated with current code.

## Report Order

1. scope and completeness;
2. chronological learning/workflow summary;
3. artifact-role inventory;
4. evidence-level assessment;
5. execution/correction findings;
6. code and data quality findings;
7. evidence gaps and priorities;
8. read-only integrity statement.

## Verification Checklist

- [ ] Allowed and excluded paths were explicit.
- [ ] Inventory totals reconcile.
- [ ] Chronology uses primary dated sources first.
- [ ] Each claim uses the strongest justified evidence level.
- [ ] Referenced artifacts were compared with physical files.
- [ ] Sensitive values were not reproduced.
- [ ] No side-effectful execution or task-owned write occurred.
