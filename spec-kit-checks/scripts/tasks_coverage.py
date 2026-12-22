"""Coverage rules: every AC made to pass by one task, coverage table, every FR in a story."""
from __future__ import annotations

from typing import List, Sequence

from tasks_parse import Block
from tasks_values import ac_id, id_list
from tasks_task_rules import task_ids

MARK = "✓"


def check_story_coverage(story: Block, acs: List[str], errors: List[str], warnings: List[str]) -> None:
    """Every AC is covered by a task (normally one: the task that writes its e2e test and makes it
    pass; a later converge fix may cover it again); the table matches Covers."""
    tasks = list(task_ids(story).values())
    if not tasks:
        errors.append(f"{story.id} (line {story.line}): story has no active task")
        return
    covered = {ac: [t.id for t in tasks if ac in id_list(t.fields.get("Covers", ""))] for ac in acs}
    for ac, by in covered.items():
        if not by:
            errors.append(f"{story.id}: {ac} is not covered by any task")
        elif len(by) > 1:
            warnings.append(f"{story.id}: {ac} is covered by {', '.join(by)}; only the task that makes "
                            f"it pass covers it, unless a later task fixes a gap found by converge")
    _check_table(story, acs, tasks, covered, errors)


def _check_table(story: Block, acs: List[str], tasks: Sequence[Block], covered: dict,
                 errors: List[str]) -> None:
    rows = [row for row in story.table if not all(set(cell) <= set("-: ") for cell in row)]
    where = f"{story.id} coverage table"
    if not rows:
        errors.append(f"{where}: missing (a '| AC | <task IDs> |' table at the end of the story)")
        return
    header, body = rows[0], rows[1:]
    expected = ["AC"] + [t.id for t in tasks]
    if header != expected:
        errors.append(f"{where}: header must be {' | '.join(expected)} (found {' | '.join(header)})")
        return
    if [row[0] for row in body] != acs:
        errors.append(f"{where}: rows must be {', '.join(acs)} in order "
                      f"(found {', '.join(row[0] for row in body)})")
        return
    for row in body:
        for task, cell in zip(tasks, row[1:]):
            if (cell == MARK) != (task.id in covered[row[0]]):
                errors.append(f"{where}: {row[0]} × {task.id} is '{cell}' but the task's Covers "
                              f"{'includes' if task.id in covered[row[0]] else 'does not include'} it")


def story_acs(story: Block, errors: List[str]) -> List[str]:
    """AC IDs of a story, in order; reports missing or duplicated ones."""
    acs = [ac_id(item) for item in story.items.get("Acceptance criteria", [])]
    if not acs:
        errors.append(f"{story.id} (line {story.line}): no acceptance criteria (- AC1: ...)")
    for ac in sorted({a for a in acs if acs.count(a) > 1}):
        errors.append(f"{story.id}: {ac} appears more than once")
    for ac in acs:
        if not ac.startswith("AC") or not ac[2:].isdigit():
            errors.append(f"{story.id}: '{ac}' is not an acceptance criterion ID (AC<n>)")
    return acs


def check_requirements(stories: List[Block], spec_frs: List[str], errors: List[str]) -> None:
    """Every active FR of spec.md is listed by at least one story, and stories list only real FRs."""
    listed = {fr: [s.id for s in stories if fr in id_list(s.fields.get("Requirements", ""))]
              for fr in spec_frs}
    for fr, by in listed.items():
        if not by:
            errors.append(f"{fr}: not covered by any story (add it to the Requirements of a story, "
                          f"with an AC when no acceptance scenario expresses it)")
    for story in stories:
        for fr in id_list(story.fields.get("Requirements", "")):
            if fr not in spec_frs:
                errors.append(f"{story.id}: Requirements lists {fr}, which is not an active FR of spec.md")
