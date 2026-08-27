#!/usr/bin/env python
from __future__ import annotations

import unittest
from pathlib import Path


SOURCE = Path(__file__).with_name("validate_skills.py").read_text(encoding="utf-8")
NAMESPACE = {"__name__": "validator_under_test"}
exec(compile(SOURCE, "validate_skills.py", "exec"), NAMESPACE)
parse_skill = NAMESPACE["parse_skill"]
load_state = NAMESPACE["load_state"]
validate_state_records = NAMESPACE["validate_state_records"]


class MemoryPath:
    def __init__(self, text: str, exists: bool = True) -> None:
        self.text = text
        self.present = exists

    def read_text(self, encoding: str | None = None) -> str:
        return self.text

    def exists(self) -> bool:
        return self.present


def skill(frontmatter: str) -> MemoryPath:
    return MemoryPath(f"---\n{frontmatter}\n---\n\n# Body\n")


class ParseSkillTests(unittest.TestCase):
    def test_accepts_portable_string_frontmatter(self) -> None:
        path = skill(
            'name: sample-skill\n'
            'description: "Sample description."\n'
            'metadata:\n'
            '  author: example-org\n'
            '  version: "1.0.0"'
        )

        fields, metadata, _, errors = parse_skill(path)

        self.assertEqual([], errors)
        self.assertEqual("sample-skill", fields["name"])
        self.assertEqual("example-org", metadata["author"])

    def test_rejects_unterminated_quoted_description(self) -> None:
        path = skill(
            'name: sample-skill\n'
            'description: "unterminated\n'
            'metadata:\n'
            '  version: "1.0.0"'
        )

        errors = parse_skill(path)[3]

        self.assertTrue(any("invalid double-quoted string" in error for error in errors))

    def test_rejects_implicit_boolean_metadata(self) -> None:
        path = skill(
            'name: sample-skill\n'
            'description: "Sample description."\n'
            'metadata:\n'
            '  version: true'
        )

        errors = parse_skill(path)[3]

        self.assertTrue(any("implicit YAML non-string" in error for error in errors))

    def test_rejects_other_implicit_yaml_types_in_metadata(self) -> None:
        for value in (".5", "1.", "12:34:56", "2026-08-15"):
            with self.subTest(value=value):
                path = skill(
                    'name: sample-skill\n'
                    'description: "Sample description."\n'
                    'metadata:\n'
                    f'  version: {value}'
                )

                errors = parse_skill(path)[3]

                self.assertTrue(any("implicit YAML non-string" in error for error in errors))

    def test_rejects_overlong_compatibility(self) -> None:
        path = skill(
            'name: sample-skill\n'
            'description: "Sample description."\n'
            f'compatibility: {"x" * 501}\n'
            'metadata:\n'
            '  version: "1.0.0"'
        )

        errors = parse_skill(path)[3]

        self.assertIn("compatibility exceeds 500 characters", errors)

    def test_rejects_empty_compatibility(self) -> None:
        path = skill(
            'name: sample-skill\n'
            'description: "Sample description."\n'
            'compatibility: ""\n'
            'metadata:\n'
            '  version: "1.0.0"'
        )

        errors = parse_skill(path)[3]

        self.assertIn("compatibility must not be empty", errors)

    def test_rejects_implicit_non_string_metadata_key(self) -> None:
        path = skill(
            'name: sample-skill\n'
            'description: "Sample description."\n'
            'metadata:\n'
            '  true: value\n'
            '  version: "1.0.0"'
        )

        errors = parse_skill(path)[3]

        self.assertTrue(any("metadata key" in error and "non-string" in error for error in errors))


class LoadStateTests(unittest.TestCase):
    def test_rejects_missing_state_file(self) -> None:
        state, errors = load_state(MemoryPath("", exists=False))

        self.assertIsNone(state)
        self.assertEqual(["file is missing"], errors)

    def test_rejects_duplicate_json_keys(self) -> None:
        state, errors = load_state(
            MemoryPath('{"schema_version": 1, "skills": {}, "skills": {}}')
        )

        self.assertIsNone(state)
        self.assertTrue(any("duplicate JSON key" in error for error in errors))

    def test_rejects_non_object_skills(self) -> None:
        state, errors = load_state(MemoryPath('{"schema_version": 1, "skills": []}'))

        self.assertIsNone(state)
        self.assertEqual(["skills must be an object"], errors)

    def test_rejects_unsupported_schema_version(self) -> None:
        state, errors = load_state(MemoryPath('{"schema_version": 2, "skills": {}}'))

        self.assertIsNone(state)
        self.assertEqual(["schema_version must be integer 1"], errors)


def record(state: str = "active", replaced_by: str | None = None) -> dict[str, object]:
    return {
        "created_by": "agent",
        "state": state,
        "pinned": False,
        "version": "1.0.0",
        "last_verified": "2026-08-15",
        "replaced_by": replaced_by,
    }


class StateSemanticsTests(unittest.TestCase):
    def test_accepts_matching_active_record(self) -> None:
        errors = validate_state_records(
            {"sample-skill": record()}, {"sample-skill"}, {"sample-skill": "1.0.0"}, set()
        )

        self.assertEqual([], errors)

    def test_rejects_archived_record_in_active_directory(self) -> None:
        errors = validate_state_records(
            {"sample-skill": record("archived")},
            {"sample-skill"},
            {"sample-skill": "1.0.0"},
            {"sample-skill"},
        )

        self.assertTrue(any("archived record remains active" in error for error in errors))

    def test_rejects_stale_record_without_active_skill(self) -> None:
        errors = validate_state_records(
            {"sample-skill": record("stale")}, set(), {}, set()
        )

        self.assertTrue(any("stale record has no active Skill" in error for error in errors))

    def test_rejects_missing_archived_skill(self) -> None:
        errors = validate_state_records(
            {"sample-skill": record("archived")}, set(), {}, set()
        )

        self.assertTrue(any("archived Skill is missing" in error for error in errors))

    def test_rejects_deprecated_record_without_replacement(self) -> None:
        errors = validate_state_records(
            {"sample-skill": record("deprecated")},
            {"sample-skill"},
            {"sample-skill": "1.0.0"},
            set(),
        )

        self.assertTrue(any("deprecated Skill must name replaced_by" in error for error in errors))

    def test_rejects_invalid_state_value(self) -> None:
        errors = validate_state_records(
            {"sample-skill": record("paused")},
            {"sample-skill"},
            {"sample-skill": "1.0.0"},
            set(),
        )

        self.assertTrue(any("invalid state" in error for error in errors))

    def test_rejects_active_version_mismatch(self) -> None:
        errors = validate_state_records(
            {"sample-skill": record()},
            {"sample-skill"},
            {"sample-skill": "2.0.0"},
            set(),
        )

        self.assertTrue(any("version mismatch" in error for error in errors))

    def test_rejects_deprecated_replacement_that_is_archived(self) -> None:
        errors = validate_state_records(
            {
                "old-skill": record("deprecated", "new-skill"),
                "new-skill": record("archived"),
            },
            {"old-skill", "new-skill"},
            {"old-skill": "1.0.0", "new-skill": "1.0.0"},
            {"new-skill"},
            {"new-skill": "1.0.0"},
        )

        self.assertTrue(any("replacement must be active or stale" in error for error in errors))

    def test_rejects_deprecated_replacement_with_malformed_record(self) -> None:
        errors = validate_state_records(
            {
                "old-skill": record("deprecated", "new-skill"),
                "new-skill": None,
            },
            {"old-skill", "new-skill"},
            {"old-skill": "1.0.0", "new-skill": "1.0.0"},
            set(),
        )

        self.assertTrue(any("replacement must be active or stale" in error for error in errors))

    def test_rejects_orphan_archived_skill_directory(self) -> None:
        errors = validate_state_records(
            {},
            set(),
            {},
            {"orphan-skill"},
            {"orphan-skill": "1.0.0"},
        )

        self.assertTrue(any("archived Skill has no state record" in error for error in errors))

    def test_rejects_archived_version_mismatch(self) -> None:
        errors = validate_state_records(
            {"old-skill": record("archived")},
            set(),
            {},
            {"old-skill"},
            {"old-skill": "2.0.0"},
        )

        self.assertTrue(any("archived version mismatch" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
