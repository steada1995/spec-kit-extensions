"""Unit tests for the fixed phrases of tasks.md written in Italian as well as in English."""
import unittest

from test_tasks_rules import edit, run


class LanguageTest(unittest.TestCase):
    def assertValid(self, text):
        errors, warnings = run(text)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_story_in_italian(self):
        self.assertValid(edit("- Story: As a user, I want to add a note.",
                              "- Story: Come utente, voglio aggiungere una nota."))
        errors, _ = run(edit("- Story: As a user, I want to add a note.", "- Story: Aggiungere note."))
        self.assertTrue(any("'Come <ruolo>, voglio <azione>.'" in e for e in errors), errors)

    def test_first_step_in_italian(self):
        self.assertValid(edit("  - [ ] e2e test for AC3, seen failing\n",
                              "  - [ ] Test E2E per AC3, visti fallire\n"))
        self.assertValid(edit("  - [ ] e2e test for AC3, seen failing\n",
                              "  - [ ] Test E2E per AC3, che falliscono\n"))
        errors, _ = run(edit("  - [ ] e2e test for AC3, seen failing\n", "  - [ ] Etichette prima\n"))
        self.assertTrue(any("the first step writes the tests" in e for e in errors), errors)

    def test_manual_verification_in_italian(self):
        manual = "    - Verified by: manual: the user adds a note in the quickstart scenario and times it\n"
        self.assertValid(edit(manual, "    - Verified by: manuale: l'utente cronometra lo scenario 1\n"))
        errors, _ = run(edit(manual, "    - Verified by: manuale:\n"))
        self.assertTrue(any("must say how the user checks it" in e for e in errors), errors)

    def test_no_dependency_in_italian(self):
        self.assertValid(edit("- Depends on: —\n", "- Depends on: nessuno\n"))

    def test_run_title_in_italian_is_a_warning(self):
        _, warnings = run(edit("### US2-T1 Delete notes", "### US2-T1 Esegui i test"))
        self.assertTrue(any("belongs to the Definition of Done" in w for w in warnings), warnings)


if __name__ == "__main__":
    unittest.main()
