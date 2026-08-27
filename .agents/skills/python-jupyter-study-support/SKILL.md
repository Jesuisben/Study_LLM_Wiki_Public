---
name: python-jupyter-study-support
description: "Use when supporting a Korean beginner studying Python, Jupyter, NumPy, or pandas; diagnose execution-order and Windows launcher issues and explain DataFrame labels, positions, filtering, and assignment precisely."
metadata:
  author: "LLM Wiki contributors"
  version: "1.0.0"
  portability: "open-agent-skill"
  scope: "repository"
  tags: "python, jupyter, pandas, beginner, korean"
---

# Python and Jupyter Study Support

## Approach

- Answer in Korean and lead with the practical conclusion.
- For screenshots, identify the exact visible code/error before explaining cause.
- Explain `왜 필요한가 → 어떻게 동작하는가 → 작은 예시 → 헷갈리는 점`.
- Keep technical terms and code exact; do not hide them behind inaccurate simplification.
- For narrow syntax questions, answer narrowly before optional detail.

## Jupyter Diagnosis

1. Confirm the exact Python executable, environment, kernel, notebook server, and current working directory.
2. Distinguish package installation from kernel selection and cell execution order.
3. Reproduce the smallest failing cell when possible.
4. Check whether a variable was defined in a previous, unexecuted, restarted, or stale cell.
5. On Windows security blocks, distinguish Smart App Control/Device Guard policy from Defender quarantine.
6. Prefer `python -m notebook` or `python -m jupyterlab` when unsigned launcher wrappers are blocked.
7. Do not recommend restoring malware-labeled files first; verify source and prefer clean reinstall from official packages.
8. State the protection tradeoff before recommending security-setting changes.

## pandas Teaching Rules

Core forms:

```python
df.loc[row_labels, column_labels]
df.iloc[row_positions, column_positions]
```

- One argument to `loc` or `iloc` selects rows.
- `df.loc[:, "column"]` selects a column by label.
- `df["column"]` is a common column shortcut.
- `iloc[1]` means the second row by integer position, not row label `1`.
- Boolean filtering returns rows where the Boolean Series is true.
- A lambda parameter name such as `df` is arbitrary; pandas passes the current object.

Always distinguish:

- row labels/index;
- column labels;
- integer positions;
- Boolean masks;
- scalar versus Series/DataFrame results.

Load [references/jupyter-security-and-pandas-indexing.md](references/jupyter-security-and-pandas-indexing.md) for worked examples.

## Notebook Evidence

A visible output can be stale. Before claiming current success, check execution order, kernel state, variables, code version, and whether the output corresponds to the current cell.

## Verification Checklist

- [ ] Exact environment and visible error were identified.
- [ ] Labels and positions were not conflated.
- [ ] The explanation used one small, accurate example.
- [ ] Security guidance did not weaken protection without explaining risk.
- [ ] Current execution was not inferred from stale notebook output.
