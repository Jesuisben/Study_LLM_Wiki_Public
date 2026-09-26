from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


CANDIDATE_META = [
    r"면접\s*(?:전|전에|에서는|직전)",
    r"실제\s*지원\s*직무가\s*정해지면",
    r"범용\s*(?:교재|연습\s*답변)",
    r"이\s*질문은",
    r"답변은\s*.+구성하겠습니다",
    r"역할표.+(?:기준|확인)",
    r"브랜치.+(?:기준|확인)",
    r"팀원\s*역할과\s*구분해서",
    r"(?:말씀|설명|답)드리겠습니다",
    r"설명하는\s*것이\s*안전",
]

ABSTRACT_STYLE = [
    r"책임\s*있게\s*대응",
    r"유연하게\s*(?:대응|협의)",
    r"역량\s*강화",
    r"책임\s*범위\s*확대",
    r"기술적\s*맥락을\s*정렬",
    r"의사결정을\s*고도화",
    r"문제\s*해결\s*프로세스를\s*전개",
    r"전체\s*처우를\s*종합적으로\s*판단",
]

INTERNAL_BOOKKEEPING = [
    r"\bsemantic[_ -]?family\b",
    r"\brequired[_ -]?slots?\b",
    r"\bcoverage[_ -]?ledger\b",
    r"\braw[_ -]?to[_ -]?canonical\b",
    r"\bmerge[_ -]?reason\b",
    r"\bpersonal[_ -]?dependency[_ -]?matrix\b",
    r"\bpersonal[_ -]?answer[_ -]?ledger\b",
    r"\bclaim[_ -]?defense[_ -]?matrix\b",
]

# User-facing prose must not expose machine-facing metadata field labels.
# The separator intentionally also allows no separator so normalized spellings such as
# ``QuestionID`` and ``ValidatorFixture`` are rejected. Delimiter handling below keeps
# legitimate explanatory prose such as
# "Runtime Metadata는 ..." readable while still rejecting "RuntimeMetadata: x".
_MACHINE_FIELD_WORDS = [
    ("Question", "ID"),
    ("Source", "ID"),
    ("Canonical", "Question", "ID"),
    ("Semantic", "Family", "ID"),
    ("Evidence", "Traceability", "ID"),
    ("Validator", "Fixture"),
    ("Test", "Fixture"),
    ("Behavior", "Fixture"),
    ("Runtime", "Metadata"),
    ("Coverage", "Status"),
    ("Answer", "Collaboration", "Status"),
    ("Fact", "Dependency", "Status"),
    ("Full", "Coverage", "Ledger"),
    ("Coverage", "Ledger"),
    ("Raw", "to", "Canonical", "Mapping"),
]


def _field_label_pattern(words: tuple[str, ...]) -> re.Pattern[str]:
    body = r"[\s_-]*".join(re.escape(word) for word in words)
    return re.compile(rf"(?<![A-Za-z0-9]){body}(?=$|[\s:=|])", re.IGNORECASE)


MACHINE_FIELD_LABELS = [
    (" ".join(words).lower(), _field_label_pattern(words))
    for words in _MACHINE_FIELD_WORDS
]

# Values that make a no-delimiter label look like an opaque machine field,
# e.g. "Question ID Q17" or "SourceID academy-42".
MACHINE_VALUE = re.compile(
    r"^(?:Q\d+|[A-Za-z][A-Za-z0-9]*-[A-Za-z0-9-]+|"
    r"revision\s*=\s*\S+|COVERED|UNCOVERED|PASS|FAIL|"
    r"Q\d+\s*(?:->|→)\s*Q\d+)\b",
    re.IGNORECASE,
)

# These identifiers are intrinsically process-oriented and are not normal study prose.
OPAQUE_INTERNAL_TOKEN = re.compile(
    r"\b(?:DRAFT_PROPOSED|USER_FEEDBACK_PENDING|REVISION_REQUIRED|READY_TO_SAY|"
    r"DEFERRED_COMPANY|NOT_REQUIRED|PERSONALIZED_COLLABORATIVE|AUTONOMOUS_TECHNICAL|"
    r"NOT_STARTED|UNDECIDED|USER_DECISION_REQUIRED|COMPANY_DEPENDENT|PERSONAL_OPINION|"
    r"TECHNICAL_DEFINITION|TECHNICAL_FLOW|TECHNICAL_COMPARISON|BINARY_PRESSURE)\b"
)

# Generic English words may be legitimate technical/domain prose. Reject them only
# when they are a bare machine value or appear in an explicit status/state field.
GENERIC_STATUS_TOKEN = r"(?:LOCKED|CONFIRMED|UNKNOWN|DEFERRED)"
BARE_GENERIC_STATUS = re.compile(rf"^\s*{GENERIC_STATUS_TOKEN}\s*$")
STATUS_FIELD = re.compile(
    rf"(?:\b[A-Za-z][A-Za-z0-9_]*_status\b|\b(?:status|state)\b|상태)\s*(?::|=|\|)\s*{GENERIC_STATUS_TOKEN}\b",
    re.IGNORECASE,
)
STATUS_TABLE = re.compile(
    rf"^\s*\|[^|]*(?:status|state|상태)[^|]*\|\s*{GENERIC_STATUS_TOKEN}\s*\|",
    re.IGNORECASE,
)


def _strip_markdown_prefix(line: str) -> str:
    text = line.strip()
    text = re.sub(r"^(?:#{1,6}\s+|>\s*|[-*+]\s+)", "", text)
    return text.strip()


def _structured_machine_metadata(line: str) -> bool:
    """Detect field-like internal metadata without banning normal prose."""
    text = _strip_markdown_prefix(line)

    # Markdown table cells: ``| Question ID | Q17 |``.
    if text.startswith("|") and text.count("|") >= 2:
        cells = [cell.strip() for cell in text.strip("|").split("|")]
        for idx, cell in enumerate(cells):
            for label_name, pattern in MACHINE_FIELD_LABELS:
                match = pattern.match(cell)
                if match and match.end() == len(cell):
                    # Most process labels are internal even when shown alone.
                    if idx + 1 < len(cells) and cells[idx + 1]:
                        return True
                    if label_name != "runtime metadata":
                        return True

    for label_name, pattern in MACHINE_FIELD_LABELS:
        for match in pattern.finditer(text):
            remainder = text[match.end():]
            stripped = remainder.lstrip()
            if not stripped:
                # A standalone machine label is bookkeeping, except that
                # "Runtime Metadata" can itself be a legitimate technical topic.
                if match.start() == 0 and label_name != "runtime metadata":
                    return True
                continue

            if stripped[0] in ":=|":
                value = stripped[1:].lstrip()
                if label_name == "runtime metadata" and not MACHINE_VALUE.match(value):
                    # Technical prose such as "Runtime Metadata: JVM type info"
                    # is study content; opaque values such as revision=4 are not.
                    continue
                return True
            if MACHINE_VALUE.match(stripped):
                return True
            # Natural-language prose following the label is allowed.
    return False


def is_internal_bookkeeping_line(line: str) -> bool:
    """Return True for machine-facing workflow/validation bookkeeping, not study prose."""
    if OPAQUE_INTERNAL_TOKEN.search(line):
        return True
    if BARE_GENERIC_STATUS.match(line):
        return True
    if STATUS_FIELD.search(line) or STATUS_TABLE.search(line):
        return True
    if _structured_machine_metadata(line):
        return True
    return any(re.search(pat, line, re.IGNORECASE) for pat in INTERNAL_BOOKKEEPING)


HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)\s*$")
SPOKEN_HEADINGS = (
    "면접에서 이렇게 답하기",
    "꼬리질문 추천 답변",
    "꼬리질문과 추천 답변",
)
ITALIC_STAR = re.compile(r"(?<!\*)\*[^*\n]+\*(?!\*)")
ITALIC_UNDER = re.compile(r"(?<![_\w])_[^_\n]+_(?![_\w])")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("markdown")
    p.add_argument("--rejected-phrases")
    return p.parse_args()


def load_rejected(path: str | None) -> list[str]:
    if not path:
        return []
    return [x.strip() for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def visible_lines(lines: list[str]) -> list[tuple[int, str]]:
    result: list[tuple[int, str]] = []
    in_fence = False
    for no, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if not in_fence:
            result.append((no, line))
    return result


def spoken_lines(lines: list[str]) -> list[tuple[int, str]]:
    result: list[tuple[int, str]] = []
    active_level: int | None = None
    active = False
    for no, line in enumerate(lines, 1):
        m = HEADING_RE.match(line)
        if m:
            level = len(m.group(1))
            title = m.group(2).strip()
            if active and active_level is not None and level <= active_level:
                active = False
                active_level = None
            if any(title.startswith(h) for h in SPOKEN_HEADINGS):
                active = True
                active_level = level
            continue
        if active and line.lstrip().startswith(">"):
            result.append((no, line.lstrip()[1:].lstrip()))
    return result


def main() -> int:
    args = parse_args()
    path = Path(args.markdown)
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    issues: list[str] = []

    # Canonical Markdown defaults to zero semantic italic outside fenced code.
    in_fence = False
    for no, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if ITALIC_STAR.search(line) or ITALIC_UNDER.search(line):
            issues.append(f"line {no}: italic: unintended Markdown italic")

    for no, line in visible_lines(lines):
        if is_internal_bookkeeping_line(line):
            issues.append(f"line {no}: internal_bookkeeping: {line.strip()}")

    for no, line in spoken_lines(lines):
        for pat in CANDIDATE_META:
            if re.search(pat, line):
                issues.append(f"line {no}: candidate_voice: {line}")
                break
        for pat in ABSTRACT_STYLE:
            if re.search(pat, line):
                issues.append(f"line {no}: spoken_style: {line}")
                break

    for phrase in load_rejected(args.rejected_phrases):
        if phrase in text:
            issues.append(f"rejected_phrase: {phrase}")

    if issues:
        print("FAIL")
        for issue in issues:
            print(issue)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
