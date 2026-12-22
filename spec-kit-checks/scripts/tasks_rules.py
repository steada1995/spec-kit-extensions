"""File and section rules of the agile tasks.md; epic, section, task and coverage rules live in their own modules."""
from __future__ import annotations

from typing import List, Sequence, Set, Tuple

from tasks_coverage import check_requirements, check_story_coverage, story_acs
from tasks_parse import Block
from tasks_epic_rules import check_feature_epic, check_platform_epic
from tasks_section_rules import check_enabler, check_story
from tasks_task_rules import check_task

ORDER_HINT = ("the Definition of Done, then any '## Platform epic:' with its enablers, then the "
              "'## Epic:' of the feature with its enablers and stories")


def check(sections: List[Block], spec_frs: List[str],
          spec_scs: Sequence[str] = ()) -> Tuple[List[str], List[str]]:
    """Return (errors, warnings) for the parsed tasks.md against the active FRs and SCs of spec.md."""
    errors: List[str] = []
    warnings: List[str] = []
    _check_layout(sections, errors)
    active = {t.id: t for s in sections if not s.removed for t in s.tasks if not t.removed}
    for section in sections:
        if section.kind == "epic":
            check_feature_epic(section, list(spec_scs), active, errors, warnings)
        elif section.kind == "platform":
            check_platform_epic(section, sections, errors, warnings)
    stories = [s for s in sections if s.kind == "story" and not s.removed]
    story_ids = {s.id for s in stories}
    enabler_ids: Set[str] = set()
    for section in sections:
        if section.kind == "enabler":
            enabler_ids.add(section.id)
            enabler_ids.update(task.id for task in section.tasks)
    earlier: Set[str] = set()
    for section in sections:
        if section.kind not in ("story", "enabler"):
            continue
        if section.removed:
            _check_removed_section(section, errors)
            continue
        acs = story_acs(section, errors) if section.kind == "story" else []
        if section.kind == "story":
            check_story(section, earlier, enabler_ids, errors, warnings)
        else:
            check_enabler(section, errors, warnings)
        for task in section.tasks:
            check_task(task, section, earlier, enabler_ids, set(acs), story_ids, errors, warnings)
            earlier.add(task.id)
        if section.kind == "story":
            check_story_coverage(section, acs, errors, warnings)
        earlier.add(section.id)
    check_requirements(stories, spec_frs, errors)
    return errors, warnings


def _check_layout(sections: List[Block], errors: List[str]) -> None:
    for kind, heading in (("dod", "## Definition of Done"), ("epic", "## Epic: <feature title>")):
        found = [s for s in sections if s.kind == kind]
        if len(found) != 1:
            errors.append(f"file: exactly one '{heading}' section is required (found {len(found)})")
    ranks = {"dod": 0, "platform": 1, "epic": 2}
    ranked = [ranks[s.kind] for s in sections if s.kind in ranks]
    if ranked != sorted(ranked):
        errors.append(f"file: sections must come in this order: {ORDER_HINT}")
    for section in sections:
        where = f"line {section.line}"
        if section.kind == "other":
            errors.append(f"{where}: unexpected section '## {section.id} {section.title}'; "
                          f"only {ORDER_HINT} (E01, US1) are allowed")
        elif section.kind in ("story", "enabler") and section.epic is None:
            errors.append(f"{section.id} ({where}): every enabler and story belongs to an epic; "
                          f"put it after '## Epic: ...' or '## Platform epic: ...'")
        elif section.kind == "story" and section.epic.kind == "platform":
            errors.append(f"{section.id} ({where}): a story belongs to the '## Epic:' of the feature, "
                          f"not to a platform epic")
    _check_unique_ids(sections, errors)


def _check_unique_ids(sections: List[Block], errors: List[str]) -> None:
    seen: Set[str] = set()
    for section in sections:
        for block in [section, *section.tasks]:
            if block.kind in ("story", "enabler", "task"):
                if block.id in seen:
                    errors.append(f"{block.id} (line {block.line}): duplicated ID")
                seen.add(block.id)


def _check_removed_section(section: Block, errors: List[str]) -> None:
    if section.order or any(not task.removed for task in section.tasks):
        errors.append(f"{section.id} (line {section.line}): a [REMOVED] section keeps only its title "
                      f"and [REMOVED] tasks")
