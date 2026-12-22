"""Integration tests for the after_specify / after_clarify hooks: spec.md only, no tasks.md yet."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_ids.py"
SPEC = ("### User Story 1 - Email on status change (Priority: P1)\n\n"
        "Customer gets an email when the order status changes.\n\n"
        "### User Story 2 - Opt out of emails (Priority: P2)\n\n"
        "Customer can turn status emails off.\n\n"
        "- **FR-001**: System MUST send an email when an order changes status\n"
        "- **FR-002**: Customers MUST be able to disable status emails\n"
        "- **FR-003**: System MUST retry failed sends for [NEEDS CLARIFICATION: how long?]\n"
        "- **SC-001**: 95% of emails are delivered within 1 minute of the status change\n")


class SpecFlowTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.feature = self.root / "specs" / "001-order-status-email"
        self.feature.mkdir(parents=True)
        (self.root / ".specify").mkdir()
        (self.root / ".specify" / "feature.json").write_text(
            '{"feature_directory": "specs/001-order-status-email"}')
        self.spec = self.feature / "spec.md"
        self.spec.write_text(SPEC)
        self.registry = self.root / "project-docs" / "plans" / "001-order-status-email" / "ids.json"

    def tearDown(self):
        self.tmp.cleanup()

    def run_check(self):
        return subprocess.run([sys.executable, str(SCRIPT)], cwd=self.root,
                              capture_output=True, text=True)

    def test_after_specify_registers_spec_ids_without_tasks(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        ids = sorted(json.loads(self.registry.read_text())["ids"])
        self.assertEqual(ids, ["FR-001", "FR-002", "FR-003", "SC-001", "US1", "US2"])

    def test_clarify_answer_keeps_ids_valid(self):
        self.run_check()
        self.spec.write_text(SPEC.replace("[NEEDS CLARIFICATION: how long?]", "up to 24 hours"))
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_clarify_renumbering_requirements_fails(self):
        self.run_check()
        before = self.registry.read_text()
        renumbered = (SPEC.replace("- **FR-001**: System MUST send an email when an order changes status\n", "")
                      .replace("FR-002", "FR-001").replace("FR-003", "FR-002"))
        self.spec.write_text(renumbered)
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("FR-003: disappeared", result.stdout)
        self.assertIn("completely different", result.stdout)
        self.assertEqual(self.registry.read_text(), before)

    def test_story_dropped_with_removed_marker_passes(self):
        self.run_check()
        self.spec.write_text(SPEC.replace("### User Story 2 - Opt out", "### User Story 2 - [REMOVED] Opt out"))
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(json.loads(self.registry.read_text())["ids"]["US2"]["status"], "removed")


if __name__ == "__main__":
    unittest.main()
