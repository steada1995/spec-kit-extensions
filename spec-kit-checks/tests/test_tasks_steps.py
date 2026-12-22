"""Unit tests for the step (sub-task) rules of the agile tasks.md: failing test first, step descriptions."""
import unittest

from test_tasks_rules import edit, run


class StepRulesTest(unittest.TestCase):
    def assertError(self, text, fragment):
        errors, _ = run(text)
        self.assertTrue(any(fragment in e for e in errors), f"'{fragment}' not in {errors}")

    def test_first_step_writes_failing_tests(self):
        self.assertError(edit("  - [ ] e2e test for AC3, seen failing\n", "  - [ ] labels first\n"),
                         "the first step writes the tests")

    def test_step_description(self):
        twice = edit("    - Description:\n", "    - Description: one\n    - Description: two\n")
        self.assertError(twice, "only one nested '- Description: ...' line per step")
        self.assertError(edit("    - Description:\n", "    - Note: x\n"), "only one nested")
        _, warnings = run(edit("  - [ ] validation, form and list", "  - [ ] validation" + " word" * 15))
        self.assertTrue(any("step title over 15 words" in w for w in warnings))


if __name__ == "__main__":
    unittest.main()
