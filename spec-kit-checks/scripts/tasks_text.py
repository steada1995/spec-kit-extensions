"""Readability of the descriptions that become ticket text: full sentences, code names kept apart."""
from __future__ import annotations

from typing import Optional


def prose_problem(text: str, allow_code: bool) -> Optional[str]:
    """Return why `text` does not read as plain sentences, or None.

    Story and enabler descriptions (allow_code=False) are for readers outside the team: no file or
    code names, which go in `Details`. Step descriptions may name files after the sentence.
    """
    text = text.strip()
    if not text:
        return None
    if text.startswith("`") or not text[0].isupper():
        return "start with a capital letter and a plain sentence, not a file or code name"
    if not text.endswith((".", ".`", ")")):
        return "write full sentences ending with a period"
    if not allow_code and "`" in text:
        return "no file or code names here; put them in 'Details'"
    return None
