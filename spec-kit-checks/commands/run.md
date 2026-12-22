---
description: "Check that IDs are stable and that tasks.md follows the story/enabler structure, then update the ID registry"
scripts:
  sh: scripts/run-checks.sh
---

## User Input

```text
$ARGUMENTS
```

## Goal

Two checks on the current feature, run by code:

- **IDs**: `US#`, `FR-###`, `SC-###` (spec.md) and `E##`, `US#-T#`, `E##-T#` (tasks.md) are never
  renumbered, reused or silently deleted. The registry `project-docs/plans/<feature>/ids.json` holds
  every ID ever assigned.
- **Tasks**: tasks.md follows the rules of the `controls` preset
  (`.specify/presets/controls/rules/tasks-rules.md`): fixed fields, every AC covered, every FR in a
  story, dependencies only on enablers or earlier work, coverage tables that match.

## Steps

1. From the repository root run `{SCRIPT}`. The feature directory comes from `.specify/feature.json`;
   if the user named another feature above, add `--feature-dir <path>`.
2. Read the exit code: `0` all checks pass (go to step 4); `1` ERROR lines (step 3; run no other
   command meanwhile); `2` environment problem (report the message and stop).
3. Fix every ERROR, then run the checks again; repeat until they exit 0.
   - **ID errors in tasks.md** (fix them yourself):
     - *disappeared without being marked [REMOVED]*: put the item back with its original ID and
       title; if it is no longer needed keep only the title, marked before the ID:
       `### [REMOVED] US1-T3 Title` (or `## [REMOVED] E02 Title`).
     - *reused with a completely different text* / *number already assigned in the past*: give the
       original ID back its original title and move the new work to a new ID, numbered after the
       highest ever assigned in that story or enabler (gaps are never filled).
     - *duplicated*: keep the ID on the original item, give the other a new ID.
   - **Task structure errors**: correct tasks.md as each message says, following
     `tasks-rules.md`. Never delete an AC, a task or a story to silence an error.
   - **ID errors in spec.md** (typically after specify or clarify): do not edit spec.md silently.
     Show the user the errors and the exact change, apply it only after approval. A dropped spec
     item stays with `[REMOVED]` (`### User Story 2 - [REMOVED] Title`, `- **FR-003**: [REMOVED] Text`).
   - Never edit `ids.json` by hand, never delete it, never lower `--threshold`.
   - WARNING lines do not block; mention them in the report.
4. Report: result of each check, number of IDs, WARNING lines, IDs added, IDs marked `[REMOVED]`,
   and how many runs were needed.

## Command line

```bash
python3 .specify/extensions/checks/scripts/run_checks.py [--feature-dir specs/001-x] [--dry-run] [--json]
python3 .specify/extensions/checks/scripts/check_ids.py   # IDs only
python3 .specify/extensions/checks/scripts/check_tasks.py # tasks.md structure only
```
