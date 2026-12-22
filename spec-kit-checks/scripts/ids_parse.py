"""Extract stable IDs from spec.md (US#, FR-###, SC-###) and tasks.md (E##, US#-T#, E##-T#, legacy T###)."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List

REMOVED = "[REMOVED]"
TASK_RE = re.compile(r"^\s*-\s*\[[ xX]\]\s+(T\d{3,})\b(.*)$")  # legacy one-line tasks
AGILE_RE = re.compile(r"^#{2,3}\s+(?:\[REMOVED\]\s+)?((?:US\d+|E\d{2,})-T\d+|E\d{2,})\b(.*)$")
REQ_RE = re.compile(r"^\s*-\s*\*\*((?:FR|SC)-\d{3,})\*\*\s*:?\s*(.*)$")
STORY_RE = re.compile(r"^(#{2,4})\s+User Story\s+(\d+)\b\s*[-–—:]?\s*(.*)$", re.I)
HEADING_RE = re.compile(r"^(#{1,6})\s")
LABEL_RE = re.compile(r"\[(?:P|VR|US\d+|REMOVED)\]", re.I)
DECOR_RE = re.compile(r"\((?:Priority:[^)]*|P\d)\)|\U0001F3AF\s*MVP", re.I)


@dataclass
class Item:
    id: str
    kind: str      # task | enabler | story | requirement | criterion
    file: str
    line: int
    text: str      # normalized identity text, used to detect a reused ID
    sha1: str      # sha1 of the whole block (line, or section for stories)
    removed: bool


def sha1(text: str) -> str:
    return hashlib.sha1(text.strip().encode("utf-8")).hexdigest()


def normalize(text: str) -> str:
    text = LABEL_RE.sub(" ", text)
    text = DECOR_RE.sub(" ", text)
    text = re.sub(r"[*`]", "", text)
    return " ".join(text.split()).strip(" -:")


def visible_lines(lines: List[str]) -> List[bool]:
    """Mark lines outside code fences and HTML comments."""
    visible, fence, comment = [], False, False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            fence = not fence
            visible.append(False)
            continue
        if not fence and "<!--" in stripped:
            comment = "-->" not in stripped.split("<!--", 1)[1]
            visible.append(False)
            continue
        if comment:
            comment = "-->" not in stripped
            visible.append(False)
            continue
        visible.append(not fence)
    return visible


def _story_section(lines: List[str], start: int, level: int) -> str:
    end = len(lines)
    for i in range(start + 1, len(lines)):
        m = HEADING_RE.match(lines[i])
        if m and len(m.group(1)) <= level:
            end = i
            break
    return "\n".join(lines[start:end])


def parse_file(path: Path, rel: str) -> List[Item]:
    lines = path.read_text(encoding="utf-8").splitlines()
    visible = visible_lines(lines)
    items: List[Item] = []
    for i, line in enumerate(lines):
        if not visible[i]:
            continue
        m = TASK_RE.match(line)
        if m:
            items.append(Item(m.group(1), "task", rel, i + 1, normalize(m.group(2)),
                              sha1(line), REMOVED in line.upper()))
            continue
        m = AGILE_RE.match(line)
        if m:
            kind = "task" if "-T" in m.group(1) else "enabler"
            items.append(Item(m.group(1), kind, rel, i + 1, normalize(m.group(2)),
                              sha1(line), REMOVED in line.upper()))
            continue
        m = REQ_RE.match(line)
        if m:
            kind = "requirement" if m.group(1).startswith("FR") else "criterion"
            items.append(Item(m.group(1), kind, rel, i + 1, normalize(m.group(2)),
                              sha1(line), REMOVED in line.upper()))
            continue
        m = STORY_RE.match(line)
        if m:
            section = _story_section(lines, i, len(m.group(1)))
            items.append(Item("US" + m.group(2), "story", rel, i + 1, normalize(m.group(3)),
                              sha1(section), REMOVED in line.upper()))
    return items
