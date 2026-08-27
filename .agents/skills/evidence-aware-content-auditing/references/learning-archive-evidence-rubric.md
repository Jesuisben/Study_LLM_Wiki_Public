# Learning Archive Evidence Rubric

| Level | Supports | Examples | Limit |
|---|---|---|---|
| Physical | Existence and inspectable structure | source, dataset, generated image, notebook, report | existence does not prove correctness |
| Embedded | A result may have occurred | screenshot, traceback, pasted output, notebook output | may be copied, stale, or detached |
| Implementation | Capability was written | function, request loop, save call, visualization code | does not prove successful execution |
| Intention | Topic was planned or taught | requirement, filename mention, expected output | no execution claim is justified |
| Reproduced | Current environment produced a verified result | rerun output and checked artifact | applies only to the tested scope |

## Strong Debugging Sequence

1. observable failure;
2. diagnosis tied to the failing operation;
3. concrete correction;
4. successful rerun or surviving artifact.

If step 4 is absent, report `correction recorded; rerun unverified`.

## Common Pitfalls

- A pasted expected result is instructional evidence unless tied to runtime-specific proof.
- `to_csv`, `savefig`, model export, or API calls prove intent when the output is absent.
- Bytecode does not prove callers, tests, branches, or numerical results passed.
- Missing notebooks weaken reproducibility but do not prove they never existed.
- A chart screenshot should be correlated with title, axes, labels, and data shape before attributing it to nearby code.
