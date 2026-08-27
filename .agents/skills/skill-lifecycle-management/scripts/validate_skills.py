#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
TOP_LEVEL_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
YAML_IMPLICIT_NON_STRING = re.compile(
    r"""(?ix)
    ^(?:
        ~|null|true|false|yes|no|on|off|
        [-+]?(?:
            0[xX][0-9a-f_]+|0[oO][0-7_]+|0[bB][01_]+|
            (?:\d[\d_]*)(?:\.[\d_]*)?(?:[eE][-+]?\d+)?|
            \.\d[\d_]*(?:[eE][-+]?\d+)?|
            \.inf|\.nan
        )|
        \d+(?::[0-5]?\d)+|
        \d{4}-\d{2}-\d{2}(?:[Tt ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[-+]\d{2}:?\d{2})?)?
    )$
    """
)


def parse_string_scalar(value: str) -> tuple[str, str | None]:
    value = value.strip()
    if not value:
        return "", "value is empty"
    if value.startswith('"'):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            return "", "invalid double-quoted string"
        if not isinstance(parsed, str):
            return "", "value must be a string"
        return parsed, None
    if value.startswith("'"):
        if len(value) < 2 or not value.endswith("'"):
            return "", "invalid single-quoted string"
        inner = value[1:-1]
        if "'" in inner.replace("''", ""):
            return "", "invalid single-quoted string"
        return inner.replace("''", "'"), None
    if value.endswith(('"', "'")):
        return "", "unmatched closing quote"
    if value.startswith(("|", ">", "[", "{")):
        return "", "only one-line string scalars are supported"
    if ": " in value or " #" in value:
        return "", "plain string contains YAML mapping or comment syntax; quote it"
    if YAML_IMPLICIT_NON_STRING.fullmatch(value):
        return "", "implicit YAML non-string value must be quoted"
    return value, None


def parse_skill(path: Path) -> tuple[dict[str, str], dict[str, str], str, list[str]]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8-sig")
    if not text.startswith("---\n"):
        return {}, {}, text, ["frontmatter must start at byte 0"]
    marker = text.find("\n---\n", 4)
    if marker < 0:
        return {}, {}, text, ["frontmatter closing marker is missing"]
    frontmatter = text[4:marker]
    body = text[marker + 5 :].strip()
    fields: dict[str, str] = {}
    metadata: dict[str, str] = {}
    top_level_seen: set[str] = set()
    section = ""
    for line_number, line in enumerate(frontmatter.splitlines(), start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith((" ", "\t")):
            if section != "metadata" or not line.startswith("  "):
                errors.append(f"unsupported nested frontmatter at line {line_number}")
                continue
            item = line.strip()
            if ":" not in item:
                errors.append(f"invalid metadata entry at line {line_number}")
                continue
            key, value = item.split(":", 1)
            key = key.strip()
            value = value.strip()
            if not key or not value:
                errors.append(f"metadata keys and values must be non-empty strings at line {line_number}")
                continue
            parsed_key, key_error = parse_string_scalar(key)
            if key_error:
                errors.append(f"metadata key {key_error} at line {line_number}")
                continue
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", parsed_key):
                errors.append(f"metadata key must use letters, digits, dot, hyphen, or underscore at line {line_number}")
                continue
            key = parsed_key
            if key in metadata:
                errors.append(f"duplicate metadata key {key!r} at line {line_number}")
                continue
            parsed, scalar_error = parse_string_scalar(value)
            if scalar_error:
                errors.append(f"metadata value for {key!r} {scalar_error} at line {line_number}")
                continue
            metadata[key] = parsed
            continue

        section = ""
        if ":" not in line:
            errors.append(f"invalid top-level frontmatter at line {line_number}")
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if key not in TOP_LEVEL_KEYS:
            errors.append(f"unexpected top-level frontmatter key {key!r} at line {line_number}")
            continue
        if key in top_level_seen:
            errors.append(f"duplicate top-level frontmatter key {key!r} at line {line_number}")
            continue
        top_level_seen.add(key)
        if key == "metadata":
            if value:
                errors.append(f"metadata must be a mapping at line {line_number}")
            section = "metadata"
        else:
            if not value:
                errors.append(f"frontmatter value for {key!r} is empty at line {line_number}")
                continue
            parsed, scalar_error = parse_string_scalar(value)
            if scalar_error:
                errors.append(f"frontmatter value for {key!r} {scalar_error} at line {line_number}")
                continue
            fields[key] = parsed
    compatibility = fields.get("compatibility", "")
    if "compatibility" in fields and not compatibility:
        errors.append("compatibility must not be empty")
    elif len(compatibility) > 500:
        errors.append("compatibility exceeds 500 characters")
    if not body:
        errors.append("body is empty")
    return fields, metadata, text, errors


def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def load_state(path: Path) -> tuple[dict[str, Any] | None, list[str]]:
    if not path.exists():
        return None, ["file is missing"]
    try:
        state = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicate_keys)
    except Exception as exc:
        return None, [f"invalid JSON: {exc}"]
    if not isinstance(state, dict):
        return None, ["top level must be an object"]
    if type(state.get("schema_version")) is not int or state.get("schema_version") != 1:
        return None, ["schema_version must be integer 1"]
    if not isinstance(state.get("skills"), dict):
        return None, ["skills must be an object"]
    return state, []


def validate_state_records(
    records: dict[str, Any],
    active_names: set[str],
    versions: dict[str, str],
    archived_names: set[str],
    archived_versions: dict[str, str] | None = None,
) -> list[str]:
    errors: list[str] = []
    prefix = ".agents/skill-state.json"
    archived_versions = archived_versions or {}
    for name in active_names:
        if name not in records:
            errors.append(f"{prefix}: missing active skill {name!r}")
    for name in archived_names:
        if name not in records:
            errors.append(f"{prefix}: archived Skill has no state record for {name!r}")
    for name, record in records.items():
        if not isinstance(record, dict):
            errors.append(f"{prefix}: record must be an object for {name!r}")
            continue
        status = record.get("state")
        if status not in {"active", "stale", "deprecated", "archived"}:
            errors.append(f"{prefix}: invalid state for {name!r}: {status!r}")
        elif status == "archived":
            if name in active_names:
                errors.append(f"{prefix}: archived record remains active for {name!r}")
            if name not in archived_names:
                errors.append(f"{prefix}: archived Skill is missing for {name!r}")
            elif record.get("version") != archived_versions.get(name):
                errors.append(
                    f"{prefix}: archived version mismatch for {name!r} "
                    f"({record.get('version')!r} != {archived_versions.get(name)!r})"
                )
        elif name not in active_names:
            errors.append(f"{prefix}: {status} record has no active Skill {name!r}")
        elif name in archived_names:
            errors.append(f"{prefix}: {status} record also has an archived Skill {name!r}")

        created_by = record.get("created_by")
        if not isinstance(created_by, str) or not created_by.strip():
            errors.append(f"{prefix}: created_by must be a non-empty string for {name!r}")
        if not isinstance(record.get("pinned"), bool):
            errors.append(f"{prefix}: pinned must be Boolean for {name!r}")
        if not isinstance(record.get("version"), str) or not record.get("version"):
            errors.append(f"{prefix}: version must be a non-empty string for {name!r}")
        verified = record.get("last_verified")
        if verified is not None:
            try:
                if not isinstance(verified, str) or date.fromisoformat(verified).isoformat() != verified:
                    raise ValueError
            except ValueError:
                errors.append(f"{prefix}: last_verified must be YYYY-MM-DD for {name!r}")
        replacement = record.get("replaced_by")
        if replacement is not None and (not isinstance(replacement, str) or not replacement.strip()):
            errors.append(f"{prefix}: replaced_by must be null or a non-empty string for {name!r}")
        if status == "deprecated":
            if not isinstance(replacement, str) or not replacement.strip():
                errors.append(f"{prefix}: deprecated Skill must name replaced_by for {name!r}")
            elif replacement == name or replacement not in records:
                errors.append(f"{prefix}: invalid replacement {replacement!r} for {name!r}")
            elif (
                replacement not in active_names
                or not isinstance(records[replacement], dict)
                or records[replacement].get("state") not in {"active", "stale"}
            ):
                errors.append(
                    f"{prefix}: replacement must be active or stale for {name!r}: {replacement!r}"
                )
        if name in active_names and record.get("version") != versions.get(name):
            errors.append(
                f"{prefix}: version mismatch for {name!r} "
                f"({record.get('version')!r} != {versions.get(name)!r})"
            )
    return errors


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    active = root / ".agents" / "skills"
    if not active.is_dir():
        return [f"active skills directory not found: {active}"]

    seen: dict[str, Path] = {}
    versions: dict[str, str] = {}
    for directory in sorted(path for path in active.iterdir() if path.is_dir()):
        if not (directory / "SKILL.md").is_file():
            errors.append(
                f"{directory.relative_to(root).as_posix()}: active Skill directory has no SKILL.md"
            )
    skills = sorted(active.glob("*/SKILL.md"))
    for path in skills:
        fields, metadata, text, local_errors = parse_skill(path)
        prefix = path.relative_to(root).as_posix()
        errors.extend(f"{prefix}: {message}" for message in local_errors)

        name = fields.get("name", "")
        description = fields.get("description", "")
        version = metadata.get("version", "")
        if not name:
            errors.append(f"{prefix}: name is missing")
        elif len(name) > 64:
            errors.append(f"{prefix}: name exceeds 64 characters")
        elif not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            errors.append(f"{prefix}: invalid skill name {name!r}")
        elif name != path.parent.name:
            errors.append(f"{prefix}: folder/name mismatch ({path.parent.name!r} != {name!r})")
        elif name in seen:
            errors.append(f"{prefix}: duplicate name also used by {seen[name]}")
        else:
            seen[name] = path
            versions[name] = version

        if not description:
            errors.append(f"{prefix}: description is missing")
        elif len(description) > 1024:
            errors.append(f"{prefix}: description exceeds 1024 characters")
        elif "<" in description or ">" in description:
            errors.append(f"{prefix}: description contains reserved angle brackets")
        if not version:
            errors.append(f"{prefix}: metadata.version is missing")
        if len(text) > 100_000:
            errors.append(f"{prefix}: SKILL.md exceeds 100,000 characters")

        for target in LINK.findall(text):
            target = target.split("#", 1)[0].strip()
            if not target or "://" in target or target.startswith("#"):
                continue
            linked = (path.parent / target).resolve()
            if not linked.exists():
                errors.append(f"{prefix}: missing linked file {target!r}")

    archive = root / ".agents" / "skill-archive"
    archived_names: set[str] = set()
    archived_versions: dict[str, str] = {}
    if archive.is_dir():
        for directory in sorted(path for path in archive.iterdir() if path.is_dir()):
            archived_names.add(directory.name)
            if not (directory / "SKILL.md").is_file():
                errors.append(
                    f"{directory.relative_to(root).as_posix()}: archived Skill directory has no SKILL.md"
                )
        for path in sorted(archive.glob("*/SKILL.md")):
            fields, metadata, text, local_errors = parse_skill(path)
            prefix = path.relative_to(root).as_posix()
            errors.extend(f"{prefix}: {message}" for message in local_errors)

            name = fields.get("name", "")
            description = fields.get("description", "")
            version = metadata.get("version", "")
            if not name:
                errors.append(f"{prefix}: name is missing")
            elif len(name) > 64:
                errors.append(f"{prefix}: name exceeds 64 characters")
            elif not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
                errors.append(f"{prefix}: invalid skill name {name!r}")
            elif name != path.parent.name:
                errors.append(f"{prefix}: folder/name mismatch ({path.parent.name!r} != {name!r})")
            else:
                archived_versions[name] = version

            if not description:
                errors.append(f"{prefix}: description is missing")
            elif len(description) > 1024:
                errors.append(f"{prefix}: description exceeds 1024 characters")
            elif "<" in description or ">" in description:
                errors.append(f"{prefix}: description contains reserved angle brackets")
            if not version:
                errors.append(f"{prefix}: metadata.version is missing")
            if len(text) > 100_000:
                errors.append(f"{prefix}: SKILL.md exceeds 100,000 characters")

            for target in LINK.findall(text):
                target = target.split("#", 1)[0].strip()
                if not target or "://" in target or target.startswith("#"):
                    continue
                linked = (path.parent / target).resolve()
                if not linked.exists():
                    errors.append(f"{prefix}: missing linked file {target!r}")

    state_path = root / ".agents" / "skill-state.json"
    state, state_errors = load_state(state_path)
    errors.extend(f".agents/skill-state.json: {message}" for message in state_errors)
    if state is not None:
        records = state["skills"]
        errors.extend(
            validate_state_records(
                records,
                set(seen),
                versions,
                archived_names,
                archived_versions,
            )
        )

    print(f"skills={len(skills)} errors={len(errors)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate repository-local portable Skills")
    parser.add_argument("root", nargs="?", default=".", help="repository root")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    errors = validate(root)
    for error in errors:
        print(f"ERROR: {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
