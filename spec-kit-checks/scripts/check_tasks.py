#!/usr/bin/env python3
"""Check the structure of the agile tasks.md: stories, enablers, task fields, AC and FR coverage.

Exit codes: 0 = no errors, 1 = structure errors, 2 = usage or environment error.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ids_registry  # noqa: E402
from ids_parse import parse_file  # noqa: E402
from tasks_parse import parse  # noqa: E402
from tasks_rules import check  # noqa: E402


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--feature-dir", help="feature directory (default: .specify/feature.json)")
    parser.add_argument("--root", help="project root (default: nearest parent with .specify/)")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    return parser.parse_args(argv)


def run(args) -> dict:
    root = Path(args.root).resolve() if args.root else ids_registry.find_root(Path.cwd().resolve())
    feature = ids_registry.feature_dir(root, args.feature_dir)
    tasks = feature / "tasks.md"
    result = {"feature": feature.relative_to(root).as_posix(), "checked": False,
              "errors": [], "warnings": [], "note": ""}
    if not tasks.is_file():
        result["note"] = "no tasks.md yet: task structure not checked"
        return result
    sections = parse(tasks)
    if not any(s.kind in ("description", "dod", "story", "enabler") for s in sections):
        result["note"] = "tasks.md is not in the story/enabler format: task structure not checked"
        return result
    spec = feature / "spec.md"
    items = [item for item in parse_file(spec, "spec.md") if not item.removed] if spec.is_file() else []
    frs = [item.id for item in items if item.kind == "requirement"]
    scs = [item.id for item in items if item.kind == "criterion"]
    result["errors"], result["warnings"] = check(sections, frs, scs)
    result["checked"] = True
    return result


def report(result: dict) -> None:
    if not result["checked"]:
        print(f"Task check SKIPPED: {result['note']}")
        return
    print(f"Task check {'FAIL' if result['errors'] else 'OK'}: {result['feature']}/tasks.md")
    for message in result["errors"]:
        print(f"  ERROR   {message}")
    for message in result["warnings"]:
        print(f"  WARNING {message}")


def main(argv=None) -> int:
    args = parse_args(argv)
    try:
        result = run(args)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Task check ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False)) if args.json else report(result)
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
