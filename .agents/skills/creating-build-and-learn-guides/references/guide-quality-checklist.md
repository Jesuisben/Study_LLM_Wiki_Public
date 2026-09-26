# Guide Quality Checklist

Run this checklist against the final candidate before claiming the guide is complete.
A failed mandatory item invalidates the candidate; correct it and re-run the affected checks.

## A. Scope and source fidelity

- [ ] The guide still targets the requested real artifact, not a pedagogically simplified substitute.
- [ ] When source/reference material exists, the current implementation and relevant source/config/test/build/package/deploy files were inspected before drafting.
- [ ] Working production/test/build/package behavior was not renamed, refactored, or reorganized merely for easier explanation.
- [ ] Historical notes, old progress, AI workflow, obsolete versions, and internal production metadata are not presented as current learner instructions.
- [ ] Project-specific values come from this project rather than a previous guide.
- [ ] Unsupported facts are identified as unknown or unverified rather than invented.

## B. Learner model and prerequisites

- [ ] The learner's starting knowledge is explicit enough to govern explanations.
- [ ] Concepts the learner already knows are not needlessly retaught.
- [ ] Every required unfamiliar concept appears before its first required use.
- [ ] No explanation relies on another unexplained concept.
- [ ] The guide teaches only the language/tooling concepts needed to understand and complete this project; it does not expand into a generic textbook.
- [ ] Important design choices explain why the project uses them, with alternatives only when they improve understanding.

## C. Build-and-learn progression

- [ ] Chapter order reflects learner prerequisites, technical dependencies, and actual build workflow rather than file-tree order alone.
- [ ] Major milestones leave the learner in an observable working state.
- [ ] Related tests follow close enough to the implementation they validate.
- [ ] Troubleshooting is placed near likely failure points instead of being deferred into one distant catch-all section.
- [ ] The guide reaches the requested end state; it does not stop at code entry when build/test/package/deploy/install/release are part of scope.

## D. Artifact completeness

For every major file the learner must create or replace:

- [ ] Exact path is given.
- [ ] Role and needed prerequisites are explained.
- [ ] The full copy-ready content is present.
- [ ] No `...`, “omitted”, “rest unchanged”, pseudo-code, or inference gap remains.
- [ ] Source code, configuration, tests, build files, package/deploy files, scripts, resources, README, license, or release metadata are included when the requested artifact genuinely requires them.
- [ ] Full-file content remains faithful to the current implementation/reference when one exists.

## E. Procedure precision

For every meaningful state-changing GUI or CLI step:

- [ ] One primary route is clear.
- [ ] The starting location or working directory is stated when relevant.
- [ ] The exact action/input/selection is stated.
- [ ] Expected visible/output result is stated.
- [ ] Created or changed files/directories are identified when relevant.
- [ ] A concrete success criterion tells the learner whether to continue.
- [ ] GUI and CLI do not both perform the same mutation unless the second is explicitly diagnostic rather than another required state change.

## F. Freshness

- [ ] Changing facts such as current stable versions, official downloads, installer screens, menus, buttons, UI options, and current service behavior were freshly checked when the guide depends on them.
- [ ] Authoritative/official sources were preferred for those changing facts.
- [ ] The guide does not present remembered UI or old version information as current.
- [ ] Stable programming concepts were not burdened with pointless freshness research.
- [ ] Any date/version-sensitive instruction records enough context to avoid looking timeless when it is not.

## G. Verification semantics

- [ ] Automated/unit tests are identified as automated evidence only.
- [ ] Integration checks are distinguished from unit-level evidence.
- [ ] Real user/runtime behavior has a separate verification scenario when automation cannot prove it.
- [ ] Installation/uninstallation, package, artifact, checksum, or distribution verification is present when those outputs are in scope.
- [ ] Each real verification procedure includes preparation, exact action, expected result, reason for that result where educationally useful, and immediate failure checks.
- [ ] The guide never calls an unexecuted physical/manual/runtime check PASS.
- [ ] If the authoring agent cannot perform a required real-world check, the guide gives the learner a concrete verification procedure and labels the state unverified/pending rather than verified.
- [ ] A final completion claim is no broader than the evidence actually obtained.

## H. Troubleshooting

- [ ] Troubleshooting focuses on realistic failures for this project.
- [ ] Each entry gives symptom, plausible cause, inspection location, corrective action, and success criterion as applicable.
- [ ] GUI remediation is used when that is the normal learner path; CLI diagnostics are added only when useful.
- [ ] Troubleshooting does not quietly introduce an alternate implementation that changes the project contract.

## I. Documentation and release scope

- [ ] README is written/finalized after the actual program/artifact behavior it documents is settled, when README is in scope.
- [ ] README sections are explained as part of learning when the learner is expected to author them.
- [ ] License text/choice is included only when the project requires it; no previous project's license is assumed.
- [ ] Git/repository/tag/release concepts are taught in prerequisite order when they are in scope and not already known.
- [ ] The guide does not fabricate a fake commit history for teaching aesthetics.

## J. Final factual audit

- [ ] Paths, filenames, commands, versions, identifiers, ports, environment variables, API names, and expected artifacts match the current project.
- [ ] Code/config snippets agree with the complete files shown elsewhere in the guide.
- [ ] Build/test/package/deploy commands agree with the actual project setup.
- [ ] Cross-references, table of contents entries, anchors, and internal links are not stale.
- [ ] No internal authoring prompt, hidden workflow, progress artifact, or irrelevant historical metadata leaked into the learner-facing guide.

## K. Markdown consistency audit

If the final deliverable is Markdown, read `guide-design-system.md` and verify:

- [ ] heading hierarchy and `---` placement;
- [ ] one-complete-sentence-per-source-line discipline in ordinary prose;
- [ ] paragraph spacing;
- [ ] bold vs inline-code semantics;
- [ ] ordered vs unordered list use;
- [ ] table consistency;
- [ ] callout consistency;
- [ ] explanatory line before every fenced block;
- [ ] fence language identifiers;
- [ ] nested fence validity;
- [ ] copy-ready full-file blocks;
- [ ] chapter opening/ending consistency;
- [ ] no late invention of new Markdown styles.

## Completion rule

The guide is complete only when all mandatory scope, fidelity, prerequisite, artifact, procedure, freshness, verification, factual, and applicable layout checks pass.
If a required real-world verification cannot be executed, the **guide itself may still be complete as an instructional artifact** only if it truthfully marks that verification as learner-executed/pending and provides a precise procedure; the underlying software/runtime result must not be claimed verified.
