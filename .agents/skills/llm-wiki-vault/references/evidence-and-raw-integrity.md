# Evidence and Raw Integrity

## Attachment Classification

Inspect every target attachment and classify it as one of:

- theory diagram or teaching illustration;
- source/input material;
- code/configuration;
- terminal/API/UI output;
- generated artifact;
- unrelated or version-mismatched support material.

Do not promote one class to another without direct evidence.

## Deterministic Raw Manifest

For the allowed target scope, record at start and end:

- sorted relative paths;
- file count;
- total bytes;
- SHA-256 per file;
- a deterministic digest over `relative_path + NUL + file_sha256 + newline`.

Compare only manifests produced from the same root, inclusion rules, path normalization, and sort order.

Also inspect target-scoped Git status and tracked/cached diff when permitted. A changed digest means the source drifted during the operation. Preserve it and report the drift.

## Hard Exclusions

If a path is forbidden from access, do not enumerate its common parent with recursive search, glob, hash, duplicate scan, or Git inspection that reveals the excluded path. Build an allowlist first and document omitted whole-tree checks.

## Static Verification

Prefer static parsing and metadata inspection over execution that could create caches, network requests, model downloads, or output files. For Python syntax, use AST parsing of extracted source in memory when possible. Never use a validation method that writes `__pycache__` beside protected raw source.

## Sensitive Data

Report category and location without reproducing secret or personal values. Distinguish high-confidence credentials from public-suitability candidates such as endpoints or infrastructure identifiers. Mask every sensitive span before displaying a source line.
