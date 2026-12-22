"""Unit tests for ID parsing and stability rules."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from ids_parse import parse_file  # noqa: E402
from ids_rules import check, updated  # noqa: E402

SPEC = """# Feature Specification: Notify
### User Story 1 - Requester gets status email (Priority: P1)
Body.
### User Story 2 - Agent sees delivery log (Priority: P2)
- **FR-001**: System MUST send an email when a ticket changes status
- **FR-002**: System MUST include the last comment
- **SC-001**: 95% of emails are delivered within 1 minute
"""
TASKS = """# Tasks
- [ ] T001 Create project structure per implementation plan
- [ ] T002 [P] [US1] Create Ticket model in src/models/ticket.py
- [x] T003 [US1] Implement status change listener in src/events/listener.py
```bash
- [ ] T999 sample inside a code fence, ignored
```
"""


def items_for(spec: str, tasks: str):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "spec.md").write_text(spec, encoding="utf-8")
        (root / "tasks.md").write_text(tasks, encoding="utf-8")
        return parse_file(root / "spec.md", "spec.md") + parse_file(root / "tasks.md", "tasks.md")


def baseline():
    return updated(items_for(SPEC, TASKS), {"schema_version": 1, "ids": {}}, "2026-11-16")


class ParseTest(unittest.TestCase):
    def test_extracts_all_kinds_and_skips_fences(self):
        ids = [i.id for i in items_for(SPEC, TASKS)]
        self.assertEqual(ids, ["US1", "US2", "FR-001", "FR-002", "SC-001", "T001", "T002", "T003"])

    def test_labels_and_priority_are_not_part_of_text(self):
        items = {i.id: i for i in items_for(SPEC, TASKS)}
        self.assertEqual(items["T002"].text, "Create Ticket model in src/models/ticket.py")
        self.assertEqual(items["US1"].text, "Requester gets status email")


class RulesTest(unittest.TestCase):
    def test_unchanged_files_pass(self):
        errors, warnings = check(items_for(SPEC, TASKS), baseline())
        self.assertEqual((errors, warnings), ([], []))

    def test_small_rewording_passes(self):
        tasks = TASKS.replace("Create Ticket model in", "Create the Ticket entity model in")
        self.assertEqual(check(items_for(SPEC, tasks), baseline())[0], [])

    def test_deleted_id_fails(self):
        tasks = TASKS.replace("- [ ] T001 Create project structure per implementation plan\n", "")
        errors = check(items_for(SPEC, tasks), baseline())[0]
        self.assertEqual(len(errors), 1)
        self.assertIn("T001: disappeared", errors[0])

    def test_removed_marker_passes_and_retires_id(self):
        tasks = TASKS.replace("T001 Create", "T001 [REMOVED] Create")
        items = items_for(SPEC, tasks)
        self.assertEqual(check(items, baseline())[0], [])
        self.assertEqual(updated(items, baseline(), "x")["ids"]["T001"]["status"], "removed")

    def test_renumbering_fails(self):
        tasks = ("# Tasks\n- [ ] T001 [P] [US1] Create Ticket model in src/models/ticket.py\n"
                 "- [x] T002 [US1] Implement status change listener in src/events/listener.py\n")
        errors = check(items_for(SPEC, tasks), baseline())[0]
        self.assertTrue(any("T001" in e and "completely different" in e for e in errors))
        self.assertTrue(any("T003: disappeared" in e for e in errors))

    def test_retired_number_reused_fails(self):
        retired = updated(items_for(SPEC, TASKS.replace("T003 [US1]", "T003 [REMOVED] [US1]")),
                          baseline(), "x")
        errors = check(items_for(SPEC, TASKS), retired)[0]
        self.assertTrue(any("T003" in e and "retired" in e for e in errors))

    def test_requirement_renumbering_fails(self):
        spec = SPEC.replace("- **FR-001**: System MUST send an email when a ticket changes status\n", "")
        spec = spec.replace("FR-002", "FR-001")
        errors = check(items_for(spec, TASKS), baseline())[0]
        self.assertTrue(any(e.startswith("FR-001") for e in errors))
        self.assertTrue(any(e.startswith("FR-002: disappeared") for e in errors))

    def test_duplicate_fails_and_gap_warns(self):
        tasks = TASKS + "- [ ] T003 Another task\n"
        self.assertTrue(any("duplicated" in e for e in check(items_for(SPEC, tasks), baseline())[0]))
        reg = baseline()
        del reg["ids"]["T002"]
        warnings = check(items_for(SPEC, TASKS), reg)[1]
        self.assertTrue(any("T002" in w for w in warnings))


if __name__ == "__main__":
    unittest.main()
