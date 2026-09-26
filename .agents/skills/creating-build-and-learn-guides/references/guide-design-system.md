# Guide Design System

Use this reference when the final guide is Markdown.
Its purpose is consistency and learner orientation, not decoration.

## 1. Document hierarchy

- Use one `#` document title.
- Use `##` for major chapters, `###` for major sections, and `####` for subsections.
- Do not use `#####` or `######` in the normal guide design.
- Use `---` only between major `##` chapters.
- Do not invent a new heading or callout style late in the document because it looks nicer locally.

## 2. Paragraph and line discipline

- In ordinary prose, keep one complete sentence per source line.
- Start the next sentence on the next line.
- Keep sentences about one small topic together; use one blank line when the small topic changes.
- Do not insert arbitrary line breaks in the middle of a sentence.
- Do not use trailing-two-space hard breaks, a line-ending backslash, or `<br>` merely to force layout.

## 3. Emphasis and inline code

Use `**bold**` mainly for:

- GUI menu/button labels;
- critical learner warnings;
- callout titles;
- fixed table labels.

Use inline code for filenames, paths, functions, variables, keys, commands, setting values, versions, package names, and other literal technical tokens.

## 4. Lists and tables

- Use numbered lists for real ordered actions.
- Put one major action in one numbered step.
- Use bullets for unordered properties, options, or conditions.
- Do not turn ordinary explanatory prose into a list without a structural reason.
- Use tables only when row/column comparison genuinely improves comprehension.
- Keep table cells short; move long explanation below the table.
- If the same orientation table is repeated for files, keep its labels and order identical throughout the guide.

A useful optional file-orientation table is:

| Item | Meaning |
|---|---|
| Path | Project-root-relative path |
| File type | What kind of file it is |
| Role | What it contributes |
| Prerequisites | Concepts needed before editing it |
| Connected files | Direct dependencies or consumers |

## 5. Full-file presentation

When the learner must create or replace a file:

1. State the exact project-root-relative path.
2. State what the file does and any prerequisite concept.
3. Introduce the code fence with a sentence saying what to do with it.
4. Provide the **entire copy-ready file**.
5. Do not use `...`, `omitted`, `same as above`, pseudo-code, or leave the rest for the learner to infer.
6. After the full file, explain its overall role, then walk through meaningful blocks in file order.
7. Re-quote only small excerpts when a specific line or block needs deeper explanation.

Do not mechanically explain every line one-by-one, and do not explain a long file only as one undifferentiated block.

## 6. Code fences and command blocks

- Explain every fenced block immediately before it.
- Use a language identifier that matches the actual content; use `text` when no reliable identifier fits.
- Keep identifiers consistent for the same content type across the document.
- For a Markdown file containing fenced blocks, use a longer outer fence so nested fences remain valid.
- Do not include shell prompt characters in copyable command blocks.
- For commands, state the working directory and the expected result or success criterion nearby.

## 7. GUI and CLI procedure presentation

For GUI actions, identify as applicable:

- the program or site;
- menu or page;
- button or control;
- input field and exact value;
- checkbox/dropdown choice;
- what must be visible when the action succeeds.

For CLI actions, identify as applicable:

- working directory;
- exact command;
- important arguments/tokens;
- expected output;
- created or changed files/directories;
- success criterion.

Choose one primary path for a state change, and end it with an observable success state.
A secondary path may be diagnostic or explanatory, but must not make the learner repeat the same mutation.

## 8. Callouts

Use ordinary Markdown blockquotes with a short bold title, for example:

> **Caution**
>
> Explain the concrete risk and what the learner should do.

Use only a small stable set of callout meanings.
If a callout becomes long, promote it to a subsection.

## 9. Major chapter openings and endings

Open each major chapter with roughly 2–4 sentences covering the relevant subset of:

- what the learner will understand;
- what they will create or change;
- how it connects to the previous chapter;
- what working state they should reach by the end.

Do not mechanically end every chapter with summary, review, quiz, and “what you learned” sections.
Use a short success-state check only when it helps the learner know whether to continue.

## 10. Text diagrams

Use a simple text diagram when structure or flow is easier to understand visually than in prose.
Use diagrams to clarify dependencies or transformations, not as decoration.

## 11. Whole-document consistency pass

At the end, inspect the entire Markdown source for:

- heading hierarchy;
- chapter separators;
- sentence/paragraph spacing;
- bold vs inline-code usage;
- list type;
- repeated table shape;
- callout shape;
- code-fence introductions and identifiers;
- nested fence correctness;
- full-file completeness;
- chapter opening/ending pattern;
- the same semantic meaning being represented with the same Markdown pattern throughout.
