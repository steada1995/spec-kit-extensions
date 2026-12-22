#!/usr/bin/env python3
"""Check that feature IDs (US#, FR-###, SC-### in spec.md; E##, US#-T#, E##-T# in tasks.md) stay stable.

Exit codes: 0 = IDs stable (registry updated), 1 = ID errors (registry untouched),
2 = usage or environment error.
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ids_registry  # noqa: E402
from ids_parse import parse_file  # noqa: E402
from ids_rules import DEFAULT_THRESHOLD, check, updated  # noqa: E402

FILES = ("spec.md", "tasks.md")


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--feature-dir", help="feature directory (default: SPECIFY_FEATURE_DIRECTORY "
                                              "or .specify/feature.json)")
    parser.add_argument("--root", help="project root (default: nearest parent with .specify/)")
    parser.add_argument("--docs-dir", help="registry base dir (default: checks-config.yml or project-docs)")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD,
                        help="minimum text similarity for a kept ID (0-1, default %(default)s)")
    parser.add_argument("--dry-run", action="store_true", help="check only, never write the registry")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    return parser.parse_args(argv)


def run(args) -> dict:
    root = Path(args.root).resolve() if args.root else ids_registry.find_root(Path.cwd().resolve())
    feature = ids_registry.feature_dir(root, args.feature_dir)
    reg_path = ids_registry.registry_path(root, ids_registry.docs_dir(root, args.docs_dir),
                                          feature)
    sources = [feature / name for name in FILES if (feature / name).is_file()]
    if not sources:
        raise FileNotFoundError(f"neither spec.md nor tasks.md found in {feature}")
    items = []
    for path in sources:
        items.extend(parse_file(path, path.relative_to(root).as_posix()))
    registry = ids_registry.load(reg_path, feature.name)
    errors, warnings = check(items, registry, args.threshold)
    written = False
    if not errors and not args.dry_run:
        ids_registry.save(reg_path, updated(items, registry, datetime.date.today().isoformat()))
        written = True
    return {"feature": feature.relative_to(root).as_posix(), "registry": reg_path.relative_to(root).as_posix(),
            "ids": len(items), "errors": errors, "warnings": warnings, "registry_updated": written}


def report(result: dict) -> None:
    status = "FAIL" if result["errors"] else "OK"
    print(f"ID check {status}: {result['ids']} IDs in {result['feature']} "
          f"(registry {result['registry']})")
    for message in result["errors"]:
        print(f"  ERROR   {message}")
    for message in result["warnings"]:
        print(f"  WARNING {message}")
    if result["errors"]:
        print("Registry NOT updated. Fix the files (restore the original ID, or keep the line and "
              "mark it [REMOVED], and give new work a new ID), then run the check again.")
    elif result["registry_updated"]:
        print("Registry updated.")


def main(argv=None) -> int:
    args = parse_args(argv)
    try:
        result = run(args)
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(f"ID check ERROR: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        report(result)
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
