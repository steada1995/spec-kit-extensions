"""Unit tests for the structure rules of the agile tasks.md."""
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

from tasks_parse import parse  # noqa: E402
from tasks_rules import check  # noqa: E402

TASKS = (HERE / "fixtures" / "tasks.md").read_text(encoding="utf-8")
FRS = ["FR-001", "FR-002", "FR-003", "FR-004"]
SCS = ["SC-001"]


def run(text: str, frs=FRS):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "tasks.md"
        path.write_text(text, encoding="utf-8")
        return check(parse(path), frs, SCS)


def edit(old: str, new: str, count: int = 1) -> str:
    assert TASKS.count(old) >= count, old
    return TASKS.replace(old, new, count)


class TasksRulesTest(unittest.TestCase):
    def assertError(self, text, fragment, frs=FRS):
        errors, _ = run(text, frs)
        self.assertTrue(any(fragment in e for e in errors), f"'{fragment}' not in {errors}")

    def test_fixture_is_valid(self):
        errors, warnings = run(TASKS)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_parse_reads_sections_tasks_fields_and_steps(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tasks.md"
            path.write_text(TASKS, encoding="utf-8")
            sections = parse(path)
        self.assertEqual([s.kind for s in sections], ["dod", "epic", "enabler", "story", "story"])
        us1 = sections[3]
        self.assertEqual([t.id for t in us1.tasks], ["US1-T1", "US1-T2", "US1-T3"])
        self.assertTrue(us1.tasks[1].removed)
        self.assertEqual(us1.tasks[0].items["Steps"][0], "[ ] e2e tests for AC1 and AC2, seen failing")
        self.assertEqual(len(us1.table), 5)

    def test_uncovered_fr(self):
        self.assertError(TASKS, "FR-005: not covered by any story", FRS + ["FR-005"])

    def test_missing_field_and_wrong_order(self):
        self.assertError(edit("- Depends on: US1-T1\n- References: contracts/ui.md\n", "- References: contracts/ui.md\n"),
                         "US1-T3 (line")

    def test_task_without_ac(self):
        self.assertError(edit("- Covers: AC1\n", "- Covers: —\n"), "covers no acceptance criterion")

    def test_unknown_ac(self):
        self.assertError(edit("- Covers: AC1\n", "- Covers: AC9\n"), "covers AC9")

    def test_ac_covered_by_one_task_only(self):
        text = edit("- Covers: AC3\n", "- Covers: AC2, AC3\n").replace("| AC2 | ✓ | |", "| AC2 | ✓ | ✓ |")
        errors, warnings = run(text)
        self.assertEqual(errors, [])
        self.assertTrue(any("AC2 is covered by US1-T1, US1-T3" in w for w in warnings), warnings)

    def test_coverage_table_must_match(self):
        self.assertError(edit("| AC3 | | ✓ |", "| AC3 | ✓ | ✓ |"), "AC3 × US1-T1")

    def test_dependency_on_later_task(self):
        self.assertError(edit("- Depends on: US1-T1\n", "- Depends on: US2-T1\n"), "depends on US2-T1")

    def test_removed_task_keeps_only_title(self):
        self.assertError(edit("### [REMOVED] US1-T2 Old idea\n", "### [REMOVED] US1-T2 Old idea\n\n- Goal: x\n"),
                         "keeps only its title")

    def test_task_id_must_match_story(self):
        self.assertError(edit("### US1-T3 Show", "### US2-T3 Show"), "task ID must be US1-T<n>")

    def test_file_title_and_run_task_are_warnings(self):
        _, warnings = run(edit("### US2-T1 Delete notes", "### US2-T1 Run src/delete.js"))
        self.assertTrue(any("names a file" in w for w in warnings))
        self.assertTrue(any("run the tests" in w for w in warnings))

    def test_unexpected_section(self):
        self.assertError(TASKS + "\n## Polish\n", "unexpected section")


if __name__ == "__main__":
    unittest.main()
