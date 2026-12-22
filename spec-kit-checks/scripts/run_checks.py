#!/usr/bin/env python3
"""Run every check of the feature: stable IDs, then the structure of tasks.md.

Exit codes: 0 = all checks pass, 1 = at least one check found errors, 2 = usage or environment error.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_ids  # noqa: E402
import check_tasks  # noqa: E402


def main(argv=None) -> int:
    args = check_ids.parse_args(argv)
    try:
        ids = check_ids.run(args)
        tasks = check_tasks.run(args)
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(f"Checks ERROR: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"ids": ids, "tasks": tasks}, indent=2, ensure_ascii=False))
    else:
        check_ids.report(ids)
        check_tasks.report(tasks)
    return 1 if ids["errors"] or tasks["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
