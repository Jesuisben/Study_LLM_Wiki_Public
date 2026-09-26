# Artifact rules vNext

**Canonical Markdown** is the only content authority. Artifact delivery is staged; the user should not receive three formats produced speculatively from an unapproved draft.

The derivation graph remains independent:

```text
Canonical Markdown
  -> PDF
  -> DOCX
```

This means `Markdown -> PDF` and `Markdown -> DOCX` are independent derivations. **PDF는 DOCX에서 파생하지 않는다.** DOCX is never derived from PDF.

## 범용 / 회사별 모드

- 범용: `Generic Canonical Coverage = Academy Required Pool ∪ Resume / Project Defense ∪ Universal Web Developer Core ∪ Additional Generic Questions`
- 회사별: `Company Coverage = Generic Canonical Coverage ∪ Company Overlay`

S+/S/A/B Priority Map, Evidence Label, Academy Label, `내 코드에서 정식 용어로` bridge, project defense, mock interview, final checklist, and required Coverage stay aligned with the approved Markdown.

## Stage A — Canonical Markdown

### Markdown approval

Create and verify the Canonical Markdown first. The user reviews content, answer quality, technical accuracy, coverage, personalization, and study structure here.

**Do not create PDF or DOCX before Markdown approval.**

If the user changes content, update Markdown and re-run affected semantic verification before asking for approval again.

## Stage B — PDF

### PDF generation

Generate PDF only from the exact approved Canonical Markdown. Keep `Markdown -> PDF` independent from DOCX.

### PDF user review

Run PDF parity/render QA, then let the user review the PDF. If the user finds a **content problem**, return to Markdown and change the canonical source. If the problem is **render-only**, keep Markdown content identity unchanged and regenerate the PDF.

**Do not create DOCX before PDF user review.**

## Stage C — DOCX

### DOCX generation

Generate DOCX from the same approved Canonical Markdown after PDF user review. Keep `Markdown -> DOCX` independent. Never derive DOCX from PDF.

Run DOCX parity/render QA and final cross-artifact verification before release.

## Derived-artifact staleness

Any canonical Markdown **content change** makes previous PDF/DOCX `STALE` as current derivatives. Parity cannot be claimed again until affected derivatives are **regenerate**d/regenerated and rechecked. A render-only PDF correction does not change Markdown content identity.

## Canonical Markdown style

- heading / bold / blockquote / table 중심
- `*italic*` / `_italic_`은 특별한 의미가 꼭 필요한 경우가 아니면 쓰지 않으며 면접 교재 최종본은 기본 0을 목표로 한다.
- spoken answer와 follow-up 답변은 blockquote/background 같은 구조로 구분하고 italic으로 구분하지 않는다.
- user-facing Markdown must not print opaque workflow IDs, internal state codes, coverage mapping tables, or validator metadata.

## Content parity

PDF와 DOCX 각각 Markdown에 대해 다음 substance/order를 보존한다.

- titles/headings
- academy question / academy prompt source-exact representative strings
- study explanation (`먼저 이해하기`)
- **spoken** answer (`면접에서 이렇게 답하기`)
- **follow-up** question/recommended answer
- useful Evidence / Academy labels
- Priority Map / 실제 공부 순서
- project-defense and interview-eve review content

줄바꿈/page break/rendering 차이는 허용하지만 의미 drift는 실패다. Internal Coverage Ledger itself is not user-facing content and must not be copied into derivatives.

## PDF visual contract — Obsidian reading fidelity

Default **Obsidian Light reading-mode** is a practical fidelity reference, not a pixel-perfect theme-cloning target. The PDF should preserve the reading quality of the approved Markdown rather than redesign it as a decorative report.

Required rendering qualities:

- clear heading hierarchy and comfortable content width/line spacing;
- clean lists and separators;
- monospaced **code block** rendering with padding and preserved indentation;
- clearly distinguished **blockquote** styling, usually a left border and/or subtle background;
- readable **table** layout without clipping or microscopic text;
- preserved bold and inline code semantics;
- correct **Korean glyph** rendering;
- body, answer, and headings default **non-italic**;
- no severe **orphaned heading** or page-break defects;
- no **clipping** or overlap in code blocks, tables, or callouts;
- no unnecessary infographic/report-style decoration.

### Obsidian Reading-Mode Fidelity gate

If an element is clear in the Markdown/Obsidian reading view but materially worse in PDF, PDF QA fails. Render all pages and inspect hierarchy, code, blockquotes, tables, glyphs, overlap, and page breaks.

Use a Korean-capable sans-serif. If installed, `Noto Sans CJK KR` is preferred. Avoid unintended `Italic` or `Oblique` fonts.

## DOCX style and QA

DOCX is a Word-friendly clean study document derived from the same approved Markdown. It should not pixel-copy the PDF.

- A4, Korean readability, clear heading hierarchy
- answer block shading/border when helpful
- sensible paragraph spacing and tables
- optional header/footer/page number
- Korean-capable sans-serif regular/bold 중심
- if installed, `Noto Sans CJK KR` preferred

### DOCX Typography Gate

본문/답변/heading/Quote는 기본 **non-italic**이다.

- `Normal`, spoken-answer/Quote, Heading styles의 unintended OOXML `w:i` = FAIL
- canonical Markdown이 semantic italic을 요구하지 않았는데 run-level italic이 있으면 FAIL
- Quote style을 사용해도 `italic=False`를 명시
- Heading style도 `italic=False`를 명시

All-page rendering checks clipping, overlap, broken glyphs, table readability, and heading/answer relationships.

## Generated Artifact Lint

Final Markdown is checked with `scripts/lint_interview_markdown.py` or an equivalent deterministic check for Candidate Voice meta, Rejected Phrase Lock, unintended Markdown italic, and user-facing cleanliness. The `internal_bookkeeping` failure class rejects workflow/routing state codes, machine-facing status/slot fields, validator/test fixture metadata, opaque question/source IDs, coverage-ledger labels, and raw-to-canonical mapping strings outside fenced code. Human-readable study labels, legitimate technical uses such as SQL `UNKNOWN`, fenced examples, and useful provenance remain allowed. Automatic lint PASS does not replace semantic correctness.

Before release, run `python scripts/evaluate_behavior_contract.py tests/behavior-eval-cases.json`. This executable pressure oracle must match both PASS and adversarial FAIL expectations for the core vNext behaviors. It is deterministic behavior-level release evidence, not a claim that an LLM was executed; when an actual agent-eval runner is available, these same invariants should be applied to observed agent outputs.

## Semantic Verification Matrix

Each ready card/follow-up must pass at least:

1. Exact/Representative Question Coverage
2. Academy Guidance Slot Coverage
3. Direct First Answer
4. Candidate Voice
5. Spoken Korean
6. Evidence Grounding
7. No Unsupported Personal Fact
8. No Unasked Defense
9. Compound Components Coverage
10. Follow-up Answerability
11. Technical Prerequisite Closure
12. Pronunciation Coverage — technical only
13. Cross-card consistency
14. Answer length / overloading
15. Coach/Answer separation
16. Semantic Dedup Safety / raw-source traceability — internal
17. Personalized collaboration lock completion
18. Full-source coverage / material omission
19. Self-Contained Study
20. Technical Truth/Freshness
21. Study-to-spoken Compression Fidelity
22. User-Facing Clean Output
23. `SELF_CONTAINED_COMPLETENESS` — every applicable ready-to-say main answer/card/follow-up is sufficient for the current question without assuming a future follow-up
24. **Spoken Interview Coherence Gate** — an **independent semantic review** of the raw final answer records complete adjacent-sentence relation coverage, actual referential ambiguity when present, answer-shape fit, and relevant current-practice linkage; deterministic validation verifies the review record rather than parsing wording
25. **Causal Attribution Gate** — every direct causal attribution is independently reviewed against source/user-confirmed support; neutral parallel facts remain allowed when no causal claim is made
26. **Narrative Role Allocation** — fact consistency remains distinct from primary-story allocation; short fact reuse is allowed but repeated full-narrative primary roles are rejected
27. Markdown approval state
28. PDF parity / Obsidian reading-mode fidelity / PDF user review state
29. DOCX canonical parity
30. stale-derived-artifact detection

The independent semantic review must examine the raw ready-to-say text itself. `scripts/evaluate_behavior_contract.py` is a deterministic completeness/schema/coverage oracle for the resulting semantic observation; it does not infer semantic truth from literal Korean/English wording and cannot substitute for that review. A missing, incomplete, malformed, or unattested semantic observation is release-failing.

Any content modification invalidates the previous completion candidate. Re-run Generated Artifact Lint and every affected downstream QA stage; 영향받는 단계는 **다시 검증**한다.
