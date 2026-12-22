"""Unit tests for the epics of the agile tasks.md: the feature Epic and the platform epics."""
import unittest

from test_tasks_rules import TASKS, edit, run

EPIC = "## Epic: Notes\n"
DESCRIPTION = "- Description: A page where one person keeps short notes: add and delete them. No accounts, no sharing.\n"
SKELETON = "## E01 Runnable, testable skeleton\n"
PLATFORM = ("## Platform epic: Project platform\n\n"
            "- Description: The skeleton shared by every feature of the project.\n\n")


def with_platform_skeleton() -> str:
    """The fixture with E01 moved under a platform epic placed before the feature Epic."""
    start, end = TASKS.index(SKELETON), TASKS.index("## US1 ")
    enabler = TASKS[start:end]
    text = TASKS[:start] + TASKS[end:]
    return text.replace(EPIC, PLATFORM + enabler + EPIC, 1)


class EpicRulesTest(unittest.TestCase):
    def assertError(self, text, fragment):
        errors, _ = run(text)
        self.assertTrue(any(fragment in e for e in errors), f"'{fragment}' not in {errors}")

    def test_feature_epic_required_once(self):
        self.assertError(edit(EPIC, ""), "exactly one '## Epic: <feature title>'")
        self.assertError(TASKS + "\n" + EPIC, "exactly one '## Epic: <feature title>'")

    def test_feature_epic_title_and_description(self):
        self.assertError(edit(EPIC, "## Epic:\n"), "write the title after 'Epic:'")
        self.assertError(edit(DESCRIPTION, ""), "'Description' must say what the feature delivers")

    def test_sections_before_any_epic(self):
        moved = edit(EPIC, "").replace("## US1 ", EPIC + "\n## US1 ", 1)
        self.assertError(moved, "E01 (line")
        self.assertError(moved, "every enabler and story belongs to an epic")

    def test_definition_of_done_comes_first(self):
        dod = "## Definition of Done\n\n- Tests written before the code and seen failing first.\n\n"
        self.assertError(edit(dod, "") + "\n" + dod, "sections must come in this order")

    def test_platform_epic_with_shared_enabler(self):
        errors, warnings = run(with_platform_skeleton())
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        errors, warnings = run(with_platform_skeleton().replace("- Enables: US1, US2\n", "- Enables: US1\n", 1))
        self.assertEqual(errors, [])
        self.assertFalse(any("enables only" in w for w in warnings), warnings)

    def test_platform_epic_rules(self):
        text = with_platform_skeleton()
        start, end = TASKS.index(SKELETON), TASKS.index("## US1 ")
        late = TASKS[:start] + TASKS[end:] + "\n" + PLATFORM + TASKS[start:end]
        self.assertError(late, "sections must come in this order")
        self.assertError(text.replace(SKELETON, "## US9 Moved story (P1)\n", 1), "not to a platform epic")
        empty = TASKS.replace(EPIC, PLATFORM + EPIC, 1)
        self.assertError(empty, "has no enabler")
        scs = text.replace("shared by every feature of the project.\n",
                           "shared by every feature of the project.\n- Success criteria:\n  - SC-001: x\n", 1)
        self.assertError(scs, "belong to the '## Epic:' of the feature")


if __name__ == "__main__":
    unittest.main()
