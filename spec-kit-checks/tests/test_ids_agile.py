"""Unit tests: stable IDs of the agile tasks.md (E##, US#-T#, E##-T#, [REMOVED] before the ID)."""
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

from ids_parse import parse_file  # noqa: E402
from ids_rules import check, updated  # noqa: E402

TASKS = (HERE / "fixtures" / "tasks.md").read_text(encoding="utf-8")


def items(text: str):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "tasks.md"
        path.write_text(text, encoding="utf-8")
        return parse_file(path, "tasks.md")


def registry():
    return updated(items(TASKS), {"schema_version": 1, "ids": {}}, "2026-12-13")


class AgileIdsTest(unittest.TestCase):
    def test_parses_enablers_and_tasks_not_story_headings(self):
        found = {i.id: i for i in items(TASKS)}
        self.assertEqual(sorted(found), ["E01", "E01-T1", "US1-T1", "US1-T2", "US1-T3", "US2-T1"])
        self.assertEqual(found["E01"].kind, "enabler")
        self.assertEqual(found["US1-T3"].text, "Show labels in the browser language")
        self.assertTrue(found["US1-T2"].removed)
        self.assertEqual(found["US1-T2"].text, "Old idea")

    def test_unchanged_file_passes(self):
        self.assertEqual(check(items(TASKS), registry()), ([], []))

    def test_deleted_task_fails(self):
        errors, _ = check(items(TASKS.replace("### [REMOVED] US1-T2 Old idea\n", "")), registry())
        self.assertTrue(any(e.startswith("US1-T2: disappeared") for e in errors), errors)

    def test_removed_id_cannot_come_back(self):
        errors, _ = check(items(TASKS.replace("### [REMOVED] US1-T2 Old idea", "### US1-T2 Old idea")),
                          registry())
        self.assertTrue(any("retired" in e for e in errors), errors)

    def test_renumbered_task_fails(self):
        text = TASKS.replace("### US1-T3 Show labels", "### US1-T4 Show labels")
        errors, _ = check(items(text), registry())
        self.assertTrue(any(e.startswith("US1-T3: disappeared") for e in errors), errors)

    def test_gap_warning_is_per_story(self):
        text = TASKS.replace("### US2-T1 Delete notes", "### US2-T1 Delete notes\n\n### US2-T2 Undo a delete")
        errors, warnings = check(items(text), registry())
        self.assertEqual((errors, warnings), ([], []))


if __name__ == "__main__":
    unittest.main()
