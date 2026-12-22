"""Rules for the content of each story and each enabler in tasks.md."""
from __future__ import annotations

import re
from typing import List, Set

from tasks_parse import Block
from tasks_text import prose_problem
from tasks_values import id_list
from tasks_task_rules import task_ids

STORY_RE = re.compile(r"^(As an? [^,]+, I want .+|Come [^,]+, voglio .+)", re.I)
STORY_FORM = "'As a <role>, I want <action>.' or 'Come <ruolo>, voglio <azione>.'"
STORY_MAX_WORDS = 20
MAX_WORDS = 80


def check_story(story: Block, earlier: Set[str], enablers: Set[str], errors: List[str],
                warnings: List[str]) -> None:
    """`earlier` holds the IDs written before the story; `enablers` every enabler and enabler task ID."""
    where = f"{story.id} (line {story.line})"
    if not STORY_RE.match(story.fields.get("Story", "")):
        errors.append(f"{where}: 'Story' must read {STORY_FORM} "
                      f"(e.g. 'Come utente, voglio aggiungere un task al backlog.')")
    if len(story.fields.get("Story", "").split()) > STORY_MAX_WORDS:
        warnings.append(f"{where}: 'Story' over {STORY_MAX_WORDS} words; keep role and action, "
                        f"details go in 'Description'")
    _check_description(story, errors, warnings)
    if not id_list(story.fields.get("Requirements", "")):
        errors.append(f"{where}: 'Requirements' must list the FRs the story covers")
    _check_story_plan(story, where, earlier, enablers, errors)


def _check_story_plan(story: Block, where: str, earlier: Set[str], enablers: Set[str],
                      errors: List[str]) -> None:
    if "Depends on" not in story.fields:
        errors.append(f"{where}: 'Depends on' must list the enablers and earlier stories it needs, or —")
    for dep in id_list(story.fields.get("Depends on", "")):
        if "-T" in dep or (dep not in enablers and dep not in earlier):
            errors.append(f"{where}: depends on {dep}; a story depends only on enablers or on stories "
                          f"written before it")


def check_enabler(enabler: Block, errors: List[str], warnings: List[str]) -> None:
    where = f"{enabler.id} (line {enabler.line})"
    _check_description(enabler, errors, warnings)
    if not enabler.fields.get("Needed for"):
        errors.append(f"{where}: 'Needed for' must say what the enabler makes possible")
    if not enabler.items.get("Acceptance criteria"):
        errors.append(f"{where}: 'Acceptance criteria' needs at least one verifiable condition")
    if not task_ids(enabler):
        errors.append(f"{where}: enabler has no active task")
    enabled = {s for t in task_ids(enabler).values() for s in id_list(t.fields.get("Enables", ""))}
    if task_ids(enabler) and not enabled:
        errors.append(f"{where}: enables no story; remove it or move its work under the story that uses it")
    shared = enabler.epic is not None and enabler.epic.kind == "platform"
    if len(enabled) == 1 and not shared:
        warnings.append(f"{where}: enables only {next(iter(enabled))}; work used by one story belongs "
                        f"under that story")


def _check_description(block: Block, errors: List[str], warnings: List[str]) -> None:
    text = block.fields.get("Description", "")
    if not text:
        errors.append(f"{block.id} (line {block.line}): 'Description' must say in a few sentences what "
                      f"this {block.kind} does")
    if "Out of scope" in block.fields and not block.fields["Out of scope"]:
        errors.append(f"{block.id} (line {block.line}): 'Out of scope' is empty; name the work that "
                      f"belongs elsewhere, with its ID, or remove the line")
    check_length(block.id, block.line, text, warnings)
    problem = prose_problem(text, allow_code=False)
    if problem:
        warnings.append(f"{block.id} (line {block.line}): 'Description' is read outside the team: {problem}")


def check_length(name: str, line: int, text: str, warnings: List[str]) -> None:
    words = len(text.split())
    if words > MAX_WORDS:
        warnings.append(f"{name} (line {line}): description of {words} words; keep it under {MAX_WORDS}, "
                        f"details belong in spec.md and plan.md")
