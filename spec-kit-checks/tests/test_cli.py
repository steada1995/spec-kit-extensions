"""Integration tests: run check_ids.py as a process against a fake Spec Kit project."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_ids.py"
SPEC = "### User Story 1 - Status email (Priority: P1)\n- **FR-001**: System MUST send an email\n"
TASKS = ("- [ ] T001 Create project structure\n"
         "- [ ] T002 [US1] Create Ticket model in src/models/ticket.py\n"
         "- [ ] T003 [US1] Implement listener in src/events/listener.py\n")


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.feature = self.root / "specs" / "001-notify"
        self.feature.mkdir(parents=True)
        (self.root / ".specify").mkdir()
        (self.root / ".specify" / "feature.json").write_text('{"feature_directory": "specs/001-notify"}')
        (self.feature / "spec.md").write_text(SPEC)
        (self.feature / "tasks.md").write_text(TASKS)
        self.registry = self.root / "project-docs" / "plans" / "001-notify" / "ids.json"

    def tearDown(self):
        self.tmp.cleanup()

    def run_check(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                              capture_output=True, text=True)

    def test_first_run_creates_registry(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = json.loads(self.registry.read_text())
        self.assertEqual(sorted(data["ids"]), ["FR-001", "T001", "T002", "T003", "US1"])
        self.assertEqual(len(data["ids"]["T002"]["sha1"]), 40)

    def test_renumbered_task_fails_and_keeps_registry(self):
        self.run_check()
        before = self.registry.read_text()
        (self.feature / "tasks.md").write_text(TASKS.replace("- [ ] T001 Create project structure\n", "")
                                               .replace("T002", "T001").replace("T003", "T002"))
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("T003: disappeared", result.stdout)
        self.assertIn("completely different", result.stdout)
        self.assertEqual(self.registry.read_text(), before)

    def test_deleted_task_fails_then_removed_marker_passes(self):
        self.run_check()
        (self.feature / "tasks.md").write_text(TASKS.replace("- [ ] T003 [US1] Implement listener in "
                                                             "src/events/listener.py\n", ""))
        self.assertEqual(self.run_check().returncode, 1)
        (self.feature / "tasks.md").write_text(TASKS.replace("T003 [US1]", "T003 [REMOVED] [US1]"))
        self.assertEqual(self.run_check().returncode, 0)
        self.assertEqual(json.loads(self.registry.read_text())["ids"]["T003"]["status"], "removed")

    def test_dry_run_json_and_explicit_feature_dir(self):
        result = self.run_check("--feature-dir", "specs/001-notify", "--dry-run", "--json")
        self.assertEqual(result.returncode, 0)
        self.assertFalse(json.loads(result.stdout)["registry_updated"])
        self.assertFalse(self.registry.exists())

    def test_missing_feature_is_usage_error(self):
        result = self.run_check("--feature-dir", "specs/nope")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
