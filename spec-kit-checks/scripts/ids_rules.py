"""ID stability rules: compare current IDs with the registry and build the update."""
from __future__ import annotations

import copy
import difflib
import re
from collections import Counter
from typing import Dict, List, Tuple

from ids_parse import Item

DEFAULT_THRESHOLD = 0.4
NUM_RE = re.compile(r"^(.*?)(\d+)$")  # US1-T2 -> ("US1-T", 2)


def similarity(a: str, b: str) -> float:
    if not a and not b:
        return 1.0
    return difflib.SequenceMatcher(None, a.lower().split(), b.lower().split()).ratio()


def _split(id_: str) -> Tuple[str, int]:
    m = NUM_RE.match(id_)
    return (m.group(1), int(m.group(2))) if m else (id_, -1)


def check(items: List[Item], registry: dict, threshold: float = DEFAULT_THRESHOLD
          ) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    known: Dict[str, dict] = registry["ids"]
    counts = Counter(item.id for item in items)
    for id_, n in sorted(counts.items()):
        if n > 1:
            where = ", ".join(f"{i.file}:{i.line}" for i in items if i.id == id_)
            errors.append(f"{id_}: duplicated ({where})")
    current = {item.id: item for item in items}
    for id_, entry in sorted(known.items()):
        if id_ in current:
            continue
        if entry["status"] == "active":
            errors.append(f"{id_}: disappeared from {entry['file']} without being marked "
                          f"[REMOVED] (last text: \"{entry['text']}\")")
        else:
            errors.append(f"{id_}: disappeared from {entry['file']}; a removed item keeps its title "
                          f"marked [REMOVED] (last text: \"{entry['text']}\")")
    highest: Dict[str, int] = {}
    for id_ in known:
        prefix, num = _split(id_)
        highest[prefix] = max(highest.get(prefix, -1), num)
    for item in items:
        entry = known.get(item.id)
        where = f"{item.file}:{item.line}"
        if entry is None:
            prefix, num = _split(item.id)
            if num < highest.get(prefix, -1):
                warnings.append(f"{item.id} ({where}): new ID below the highest assigned "
                                f"{prefix}{highest[prefix]}; new IDs take the number after the highest ever assigned (gaps are never filled)")
            continue
        if entry["status"] == "removed" and not item.removed:
            errors.append(f"{item.id} ({where}): number already assigned in the past and retired "
                          f"(was: \"{entry['text']}\"); use a new ID")
            continue
        score = similarity(entry["text"], item.text)
        if score < threshold:
            errors.append(f"{item.id} ({where}): ID reused with a completely different text "
                          f"(similarity {score:.2f}); was \"{entry['text']}\", now \"{item.text}\"")
    return errors, warnings


def updated(items: List[Item], registry: dict, today: str) -> dict:
    data = copy.deepcopy(registry)
    for item in items:
        entry = data["ids"].setdefault(item.id, {"first_seen": today})
        entry.update({
            "kind": item.kind, "file": item.file, "text": item.text, "sha1": item.sha1,
            "status": "removed" if item.removed else "active", "last_seen": today,
        })
    return data
