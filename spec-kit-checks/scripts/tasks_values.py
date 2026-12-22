"""Read the values of tasks.md fields: ID lists such as `AC1, AC3` and AC labels."""
from __future__ import annotations

import re
from typing import List


def id_list(value: str) -> List[str]:
    """Split a field such as `AC1, AC3` or `—` into its IDs."""
    if value.strip().lower() in ("", "—", "-", "none", "nessuno"):
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def ac_id(item: str) -> str:
    """`AC6 (FR-003): text` -> `AC6`; `SC-001: text` -> `SC-001`."""
    return re.split(r"[\s:(]", item, maxsplit=1)[0]
