"""Parse the agile tasks.md: `## Epic:` / `## Platform epic:` with the enablers and stories that follow
it, `## ` story/enabler, `### ` task, `- Key: value` fields, `- [ ]` steps with an optional nested
`- Description:` line."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from ids_parse import visible_lines

SECTION_RE = re.compile(r"^##\s+(\[REMOVED\]\s+)?(\S+)\s*(.*?)\s*$")
TASK_RE = re.compile(r"^###\s+(\[REMOVED\]\s+)?(\S+)\s*(.*?)\s*$")
FIELD_RE = re.compile(r"^- ([A-Z][A-Za-z ]*?):\s*(.*?)\s*$")
ITEM_RE = re.compile(r"^\s{2,3}- (.*?)\s*$")
DETAIL_RE = re.compile(r"^\s{4,}- (.*?)\s*$")
ROW_RE = re.compile(r"^\|(.*)\|\s*$")
STORY_ID = re.compile(r"^US\d+$")
ENABLER_ID = re.compile(r"^E\d{2,}$")
EPIC_RE = re.compile(r"^(epic|platform epic):\s*(.*)$", re.I)
DOD_TITLE = "definition of done"


@dataclass
class Block:
    """A section (epic, platform epic, Definition of Done, enabler, story, other) or a task."""

    id: str
    kind: str          # epic | platform | dod | enabler | story | other | task
    title: str
    line: int
    removed: bool
    fields: Dict[str, str] = field(default_factory=dict)
    items: Dict[str, List[str]] = field(default_factory=dict)
    order: List[str] = field(default_factory=list)
    tasks: List["Block"] = field(default_factory=list)
    table: List[List[str]] = field(default_factory=list)
    stray: List[int] = field(default_factory=list)   # item lines with no field above them
    text: List[str] = field(default_factory=list)    # plain paragraph lines
    details: List[Tuple[str, int, str]] = field(default_factory=list)  # (field, item index, nested line)
    epic: Optional["Block"] = None                   # the epic an enabler or story belongs to


def _section(token: str, rest: str, removed: bool, line: int) -> Block:
    heading = f"{token} {rest}".strip()
    m = EPIC_RE.match(heading)
    if m:
        name = "Epic" if m.group(1).lower() == "epic" else "Platform epic"
        return Block(name, "epic" if name == "Epic" else "platform", m.group(2), line, removed)
    if heading.lower() == DOD_TITLE:
        kind = "dod"
    elif STORY_ID.match(token):
        kind = "story"
    elif ENABLER_ID.match(token):
        kind = "enabler"
    else:
        kind = "other"
    return Block(token, kind, rest, line, removed)


def _add_line(block: Block, line: str, number: int) -> None:
    m = FIELD_RE.match(line)
    if m:
        block.fields[m.group(1)] = m.group(2)
        block.items.setdefault(m.group(1), [])
        block.order.append(m.group(1))
        return
    m = DETAIL_RE.match(line)
    if m and block.order and block.items[block.order[-1]]:
        key = block.order[-1]
        block.details.append((key, len(block.items[key]) - 1, m.group(1)))
        return
    m = ITEM_RE.match(line)
    if m:
        if block.order:
            block.items[block.order[-1]].append(m.group(1))
        else:
            block.stray.append(number)
    elif line.strip() and not line.startswith("**"):
        block.text.append(line.strip())


def parse(path: Path) -> List[Block]:
    """Return the `## ` sections of tasks.md in file order, each with its `### ` tasks."""
    lines = path.read_text(encoding="utf-8").splitlines()
    visible = visible_lines(lines)
    sections: List[Block] = []
    current: Optional[Block] = None
    epic: Optional[Block] = None
    for i, line in enumerate(lines):
        if not visible[i]:
            continue
        m = SECTION_RE.match(line)
        if m and not line.startswith("###"):
            current = _section(m.group(2), m.group(3), bool(m.group(1)), i + 1)
            if current.kind in ("epic", "platform"):
                epic = current
            elif current.kind in ("story", "enabler"):
                current.epic = epic
            sections.append(current)
            continue
        if current is None:
            continue
        m = TASK_RE.match(line)
        if m:
            current.tasks.append(Block(m.group(2), "task", m.group(3), i + 1, bool(m.group(1))))
            continue
        row = ROW_RE.match(line)
        if row:
            current.table.append([cell.strip() for cell in row.group(1).split("|")])
            continue
        _add_line(current.tasks[-1] if current.tasks else current, line, i + 1)
    return sections

