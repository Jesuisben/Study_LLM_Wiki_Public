# Obsidian Wikilink Validation

## Safe Parsing Order

1. Ignore fenced code regions before scanning document links.
2. Capture all text inside each `[[...]]` pair.
3. Normalize the escaped table alias separator `\|` to `|`.
4. Split once on `|` to remove the alias.
5. Remove any `#heading` or block suffix for page-existence checks.
6. Normalize path separators and remove an optional `.md` suffix.
7. Resolve a path-qualified target exactly against Wiki-relative stems.
8. Resolve a basename-only target only when exactly one page matches.

Zero matches are broken. Multiple matches are ambiguous.

## False-Positive Signal

If reported failures end in a literal backslash and occur in Markdown tables, inspect the parser before editing any Wiki page. Fix the validator, rerun the complete scan, and keep valid escaped aliases unchanged.

## Compact Pattern

```python
from pathlib import Path
import re

LINK = re.compile(r"\[\[([^\]]+)\]\]")

def normalize_target(inner: str) -> str:
    inner = inner.replace("\\|", "|")
    target = inner.split("|", 1)[0].split("#", 1)[0]
    return target.strip().replace("\\", "/").removesuffix(".md")
```
