"""Load, locate and save the per-feature ID registry (ids.json)."""
from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Optional

SCHEMA_VERSION = 1
CONFIG_REL = Path(".specify/extensions/checks/checks-config.yml")
DEFAULT_DOCS_DIR = "project-docs"


def find_root(start: Path) -> Path:
    for candidate in [start, *start.parents]:
        if (candidate / ".specify").is_dir():
            return candidate
    raise FileNotFoundError("not inside a Spec Kit project (no .specify/ found)")


def docs_dir(root: Path, override: Optional[str]) -> str:
    if override:
        return override
    config = root / CONFIG_REL
    if config.is_file():
        m = re.search(r"^docs_dir:\s*[\"']?([^\"'#\n]+?)[\"']?\s*(#.*)?$",
                      config.read_text(encoding="utf-8"), re.M)
        if m:
            return m.group(1).strip()
    return DEFAULT_DOCS_DIR


def feature_dir(root: Path, override: Optional[str]) -> Path:
    value = override or os.environ.get("SPECIFY_FEATURE_DIRECTORY")
    if not value:
        feature_json = root / ".specify" / "feature.json"
        if feature_json.is_file():
            value = json.loads(feature_json.read_text(encoding="utf-8")).get("feature_directory")
    if not value:
        raise FileNotFoundError(
            "feature directory unknown: pass --feature-dir, set SPECIFY_FEATURE_DIRECTORY "
            "or run the specify command to create .specify/feature.json")
    path = Path(value)
    path = path if path.is_absolute() else root / path
    if not path.is_dir():
        raise FileNotFoundError(f"feature directory not found: {path}")
    return path


def registry_path(root: Path, docs_dir: str, feature: Path) -> Path:
    return root / docs_dir / "plans" / feature.name / "ids.json"


def load(path: Path, feature_name: str) -> dict:
    if not path.is_file():
        return {"schema_version": SCHEMA_VERSION, "feature": feature_name, "ids": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != SCHEMA_VERSION or not isinstance(data.get("ids"), dict):
        raise ValueError(f"unsupported or corrupt registry: {path}")
    return data


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".ids.", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False, sort_keys=True)
        handle.write("\n")
    os.replace(tmp, path)
