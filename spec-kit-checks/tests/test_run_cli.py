"""Integration tests: run_checks.py as a process on a fake Spec Kit project with an agile tasks.md."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "run_checks.py"
FIXTURES = HERE / "fixtures"


class RunChecksTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.feature = self.root / "specs" / "001-notes"
        self.feature.mkdir(parents=True)
        (self.root / ".specify").mkdir()
        (self.root / ".specify" / "feature.json").write_text('{"feature_directory": "specs/001-notes"}')
        (self.feature / "spec.md").write_text((FIXTURES / "spec.md").read_text())
        self.tasks = self.feature / "tasks.md"
        self.tasks.write_text((FIXTURES / "tasks.md").read_text())
        self.registry = self.root / "project-docs" / "plans" / "001-notes" / "ids.json"

    def tearDown(self):
        self.tmp.cleanup()

    def run_checks(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                              capture_output=True, text=True)

    def test_valid_feature_passes_and_registers_ids(self):
        result = self.run_checks()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ID check OK", result.stdout)
        self.assertIn("Task check OK", result.stdout)
        ids = json.loads(self.registry.read_text())["ids"]
        self.assertEqual(ids["US1-T2"]["status"], "removed")
        self.assertEqual(ids["E01"]["kind"], "enabler")
        self.assertIn("FR-004", ids)

    def test_structure_error_fails(self):
        self.tasks.write_text(self.tasks.read_text().replace("- Covers: AC1\n", "- Covers: —\n"))
        result = self.run_checks()
        self.assertEqual(result.returncode, 1)
        self.assertIn("Task check FAIL", result.stdout)
        self.assertIn("covers no acceptance criterion", result.stdout)

    def test_deleted_task_fails_then_removed_title_passes(self):
        self.run_checks()
        text = self.tasks.read_text()
        start = text.index("### US2-T1")
        block = text[start:text.index("**Coverage**", start)]
        self.tasks.write_text(text.replace(block, ""))
        self.assertEqual(self.run_checks().returncode, 1)
        removed = text.replace(block, "### [REMOVED] US2-T1 Delete notes\n\n### US2-T2 Delete a note\n"
                               + block.split("\n", 1)[1]).replace("| AC | US2-T1 |", "| AC | US2-T2 |")
        self.tasks.write_text(removed)
        result = self.run_checks()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_legacy_tasks_skip_structure_check(self):
        self.tasks.write_text("- [ ] T001 Create project structure\n")
        result = self.run_checks("--json")
        data = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertFalse(data["tasks"]["checked"])

    def test_no_tasks_yet(self):
        self.tasks.unlink()
        result = self.run_checks()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Task check SKIPPED", result.stdout)

    def test_missing_feature_is_usage_error(self):
        self.assertEqual(self.run_checks("--feature-dir", "specs/nope").returncode, 2)


if __name__ == "__main__":
    unittest.main()
