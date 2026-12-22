"""Rules for the epics of tasks.md: the `## Epic:` of the feature, its success criteria and how each
criterion is verified once all stories are done; the `## Platform epic:` of shared enablers."""
from __future__ import annotations

import re
from typing import Dict, List

from tasks_parse import Block
from tasks_section_rules import check_length
from tasks_values import ac_id, id_list

FIELD = "Success criteria"
VERIFIED = "Verified by:"
MANUAL_RE = re.compile(r"^manuale?:\s*(.*)$", re.I)
SC_RE = re.compile(r"\bSC-\d{3}\b")
FORM = ("'Verified by: US1-T3, US2-T1' (the tasks whose tests show it) or "
        "'Verified by: manual: <how>' ('manuale:' also accepted)")


def check_feature_epic(section: Block, spec_scs: List[str], tasks: Dict[str, Block],
                       errors: List[str], warnings: List[str]) -> None:
    """`tasks` holds every active task of the file by ID."""
    _check_heading(section, "what the feature delivers, for whom and what is out of scope",
                   errors, warnings)
    items = section.items.get(FIELD, [])
    listed = [ac_id(item) for item in items]
    for sc in spec_scs:
        if sc not in listed:
            errors.append(f"Epic: success criterion {sc} of spec.md is missing from '{FIELD}'")
    for sc in listed:
        if sc not in spec_scs:
            errors.append(f"Epic: '{FIELD}' lists {sc}, which is not an active SC of spec.md")
    verified = _verifications(section, listed, errors)
    for sc, value in verified.items():
        _check_verification(sc, value, tasks, errors)
    _check_cited(verified, tasks, warnings)


def check_platform_epic(section: Block, sections: List[Block], errors: List[str],
                        warnings: List[str]) -> None:
    """A platform epic holds only enablers shared by several features, and no success criteria."""
    where = f"Platform epic (line {section.line})"
    _check_heading(section, "what the shared enablers build and which features use them",
                   errors, warnings)
    if FIELD in section.fields:
        errors.append(f"{where}: success criteria of spec.md belong to the '## Epic:' of the feature")
    if not any(s.kind == "enabler" and s.epic is section for s in sections):
        errors.append(f"{where}: has no enabler; a platform epic holds the enablers shared by "
                      f"several features")


def _check_heading(section: Block, what: str, errors: List[str], warnings: List[str]) -> None:
    name = section.id
    where = f"{name} (line {section.line})"
    if not section.title:
        errors.append(f"{where}: write the title after '{name}:'")
    text = section.fields.get("Description", "")
    if not text:
        errors.append(f"{where}: 'Description' must say {what}")
    check_length(name, section.line, text, warnings)


def _verifications(section: Block, listed: List[str], errors: List[str]) -> Dict[str, str]:
    """Map each listed SC to its single nested `Verified by:` value."""
    found: Dict[str, List[str]] = {sc: [] for sc in listed}
    for key, index, line in section.details:
        if key == FIELD and line.startswith(VERIFIED) and index < len(listed):
            found[listed[index]].append(line[len(VERIFIED):].strip())
    for sc, values in found.items():
        if len(values) != 1:
            errors.append(f"Epic: {sc} needs exactly one nested line {FORM}")
    return {sc: values[0] for sc, values in found.items() if len(values) == 1}


def _check_verification(sc: str, value: str, tasks: Dict[str, Block], errors: List[str]) -> None:
    manual = MANUAL_RE.match(value)
    if manual:
        if not manual.group(1).strip():
            errors.append(f"Epic: {sc} 'Verified by: manual:' must say how the user checks it")
        return
    ids = id_list(value)
    if not ids:
        errors.append(f"Epic: {sc} 'Verified by' is empty; write {FORM}")
    for task_id in ids:
        if task_id not in tasks:
            errors.append(f"Epic: {sc} is verified by {task_id}, which is not an active task")


def _check_cited(verified: Dict[str, str], tasks: Dict[str, Block], warnings: List[str]) -> None:
    """A task that names an SC in its `Done when` should be among the SC's verifiers."""
    for task_id, task in tasks.items():
        done_when = " ".join([task.fields.get("Done when", ""), *task.items.get("Done when", [])])
        for sc in sorted(set(SC_RE.findall(done_when))):
            if sc in verified and task_id not in id_list(verified[sc]):
                warnings.append(f"{task_id} (line {task.line}): its 'Done when' names {sc}; add "
                                f"{task_id} to the 'Verified by' of {sc}")
