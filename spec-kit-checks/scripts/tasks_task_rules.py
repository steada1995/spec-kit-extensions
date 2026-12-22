"""Rules for one `### ` task: fixed fields, links to ACs or stories, dependencies, steps."""
from __future__ import annotations

import re
from typing import Dict, List, Set

from tasks_parse import Block
from tasks_text import prose_problem
from tasks_values import id_list

STORY_FIELDS = ["Goal", "Covers", "Depends on", "References", "Done when", "Steps"]
ENABLER_FIELDS = ["Goal", "Enables", "Depends on", "References", "Done when", "Steps"]
STEP_RE = re.compile(r"^\[[ xX]\]\s+\S")
STEP_DETAIL_RE = re.compile(r"^Description:\s*(.*)$")
MAX_STEP_WORDS = 15
TEST_FIRST_RE = re.compile(r"test.*(fail|falli)|(fail|falli).*test", re.I)
FILE_TITLE_RE = re.compile(r"(\S+/\S+|\S+\.(?:js|jsx|ts|tsx|mjs|py|java|go|json|md|yml|yaml)\b)")
RUN_TITLE_RE = re.compile(r"^(run|execute|launch|esegui|eseguire|lancia|lanciare)\b", re.I)


def check_task(task: Block, parent: Block, earlier: Set[str], enablers: Set[str],
               acs: Set[str], stories: Set[str], errors: List[str], warnings: List[str]) -> None:
    """Append to errors/warnings every problem of one task; `earlier` holds the IDs written before it."""
    where = f"{task.id} (line {task.line})"
    if not task.id.startswith(f"{parent.id}-T") or not task.id[len(parent.id) + 2:].isdigit():
        errors.append(f"{where}: task ID must be {parent.id}-T<n> inside {parent.id}")
    if task.removed:
        if task.order:
            errors.append(f"{where}: a [REMOVED] task keeps only its title, no fields or steps")
        return
    expected = STORY_FIELDS if parent.kind == "story" else ENABLER_FIELDS
    if task.order != expected:
        errors.append(f"{where}: fields must be exactly, in this order: {', '.join(expected)} "
                      f"(found: {', '.join(task.order) or 'none'})")
    if parent.kind == "story":
        covers = id_list(task.fields.get("Covers", ""))
        if not covers:
            errors.append(f"{where}: covers no acceptance criterion; a story task must cover at least one")
        for ac in covers:
            if ac not in acs:
                errors.append(f"{where}: covers {ac}, which is not an acceptance criterion of {parent.id}")
    else:
        enabled = id_list(task.fields.get("Enables", ""))
        if not enabled:
            errors.append(f"{where}: enables no story; an enabler task must list the stories it enables")
        for story in enabled:
            if story not in stories:
                errors.append(f"{where}: enables {story}, which is not a story of this file")
    _check_dependencies(task, parent, where, earlier, enablers, errors)
    if not task.items.get("Done when"):
        errors.append(f"{where}: 'Done when' needs at least one verifiable condition")
    steps = task.items.get("Steps", [])
    if not steps or not all(STEP_RE.match(step) for step in steps):
        errors.append(f"{where}: Steps must be a non-empty list of '- [ ] step' checkboxes")
    if steps and not TEST_FIRST_RE.search(steps[0]):
        errors.append(f"{where}: the first step writes the tests and sees them fail "
                      f"(e.g. '- [ ] Test E2E per AC1, visti fallire' or '- [ ] E2E tests for AC1, seen failing')")
    _check_steps(task, where, steps, errors, warnings)
    _check_title(task, where, warnings)


def _check_dependencies(task: Block, parent: Block, where: str, earlier: Set[str], enablers: Set[str],
                        errors: List[str]) -> None:
    declared = id_list(parent.fields.get("Depends on", ""))
    for dep in id_list(task.fields.get("Depends on", "")):
        if dep not in earlier and dep not in enablers:
            errors.append(f"{where}: depends on {dep}, which is neither an enabler nor written before it")
        owner = dep.split("-T")[0]
        if parent.kind == "story" and owner != parent.id and owner not in declared:
            errors.append(f"{where}: depends on {dep}; add {owner} to the 'Depends on' of {parent.id}")


def _check_steps(task: Block, where: str, steps: List[str], errors: List[str], warnings: List[str]) -> None:
    described: Set[int] = set()
    for key, index, text in task.details:
        m = STEP_DETAIL_RE.match(text)
        if key != "Steps" or not m or index in described:
            errors.append(f"{where}: only one nested '- Description: ...' line per step is allowed ('{text}')")
        described.add(index)
        problem = prose_problem(m.group(1), allow_code=True) if m else None
        if problem:
            warnings.append(f"{where}: step description '{m.group(1)[:40]}...' becomes a ticket: {problem}")
    for step in steps:
        if len(step.split()) - 1 > MAX_STEP_WORDS:
            warnings.append(f"{where}: step title over {MAX_STEP_WORDS} words ('{step[:40]}...'); "
                            f"move the details to its '- Description:' line")


def _check_title(task: Block, where: str, warnings: List[str]) -> None:
    if FILE_TITLE_RE.search(task.title):
        warnings.append(f"{where}: title names a file ('{task.title}'); say the result, name files in Steps")
    if RUN_TITLE_RE.match(task.title):
        warnings.append(f"{where}: title is an action like 'run the tests'; that belongs to the Definition of Done")


def task_ids(section: Block) -> Dict[str, Block]:
    """Active tasks of a section by ID, in file order."""
    return {task.id: task for task in section.tasks if not task.removed}
