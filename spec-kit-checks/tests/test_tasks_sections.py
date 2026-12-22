"""Unit tests for the Definition of Done, story and enabler rules of the agile tasks.md."""
import unittest

from test_tasks_rules import TASKS, edit, run


class SectionRulesTest(unittest.TestCase):
    def assertError(self, text, fragment):
        errors, _ = run(text)
        self.assertTrue(any(fragment in e for e in errors), f"'{fragment}' not in {errors}")

    def test_story_sentence(self):
        self.assertError(edit("- Story: As a user, I want to add a note.",
                              "- Story: Add notes."), "'Story' must read")

    def test_enabler_enabling_nothing(self):
        self.assertError(edit("- Enables: US1, US2\n", "- Enables: —\n"), "enables no story")

    def test_enabler_for_one_story_is_a_warning(self):
        errors, warnings = run(edit("- Enables: US1, US2\n", "- Enables: US1\n"))
        self.assertEqual(errors, [])
        self.assertTrue(any("enables only US1" in w for w in warnings))

    def test_definition_of_done_once_and_first(self):
        self.assertError(edit("## Definition of Done\n\n- Tests written before the code and seen failing first.\n\n", ""),
                         "exactly one '## Definition of Done'")

    def test_story_dependencies(self):
        self.assertError(edit("- Depends on: US1\n- Requirements: FR-004",
                              "- Depends on: E01\n- Requirements: FR-004"),
                         "add US1 to the 'Depends on' of US2")
        self.assertError(edit("- Depends on: E01\n- Requirements: FR-001",
                              "- Depends on: US2\n- Requirements: FR-001"),
                         "depends on US2; a story depends only on")

    def test_descriptions_read_as_sentences(self):
        _, warnings = run(edit("- Description: The user removes a note they no longer need.",
                               "- Description: `TodoItem.jsx` delete button"))
        self.assertTrue(any("US2" in w and "plain sentence" in w for w in warnings), warnings)
        _, warnings = run(edit("removes a note they no longer need.", "removes a `note` they no longer need."))
        self.assertTrue(any("put them in 'Details'" in w for w in warnings), warnings)
        _, warnings = run(edit("Check a blank text", "check a blank text"))
        self.assertTrue(any("becomes a ticket" in w for w in warnings), warnings)

    def test_success_criteria_of_the_feature(self):
        self.assertError(edit("  - SC-001: a note is added in under 5 seconds\n", "  - SC-009: other\n"),
                         "success criterion SC-001 of spec.md is missing")

    def test_success_criteria_are_verified(self):
        manual = "    - Verified by: manual: the user adds a note in the quickstart scenario and times it\n"
        self.assertError(edit(manual, ""), "SC-001 needs exactly one nested line")
        self.assertError(edit(manual, manual + manual), "SC-001 needs exactly one nested line")
        self.assertError(edit(manual, "    - Verified by: manual:\n"), "must say how the user checks it")
        self.assertError(edit(manual, "    - Verified by: US1-T2\n"), "verified by US1-T2, which is not an active task")
        self.assertError(edit(manual, "    - Verified by: US1-T9\n"), "verified by US1-T9, which is not")
        errors, warnings = run(edit(manual, "    - Verified by: US1-T1, US2-T1\n"))
        self.assertEqual(errors, [])

    def test_task_naming_an_sc_should_verify_it(self):
        errors, warnings = run(edit("  - the smoke test opens the empty page\n",
                                    "  - the smoke test opens the empty page (SC-001)\n"))
        self.assertEqual(errors, [])
        self.assertTrue(any("E01-T1" in w and "'Verified by' of SC-001" in w for w in warnings), warnings)

    def test_story_and_enabler_description(self):
        self.assertError(edit("- Description: The user removes a note they no longer need.\n", ""),
                         "US2 (line")
        self.assertError(edit("- Description: An empty page with its build and test commands, the starting point of every story.\n", ""),
                         "what this enabler does")
        self.assertError(edit("- Out of scope: deleting (US2)\n", "- Out of scope:\n"), "'Out of scope' is empty")
        _, warnings = run(edit("they no longer need.", "they no longer need." + " word" * 80))
        self.assertTrue(any("keep it under 80" in w for w in warnings))


if __name__ == "__main__":
    unittest.main()
