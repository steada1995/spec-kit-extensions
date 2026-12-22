# Spec Kit Checks extension

Spec Kit extension (`checks`, formerly `ids`) with the checks that run by code after `specify`,
`clarify`, `tasks`, `implement` and `converge`. Works with Spec Kit `>=1.4.0,<1.5.0`; needs
`python3` >= 3.9.

## Checks

- **Stable IDs**: an assigned ID is never renumbered, reused for something else or deleted.
  Each feature has its own registry, `project-docs/plans/<feature-directory-name>/ids.json`, with
  every ID ever assigned: text, sha1 of its block and status (`active` / `removed`). The IDs are:
  - in spec.md `US#` (User Story), `FR-###` (Functional Requirement), `SC-###` (Success Criterion);
  - in tasks.md `E##` (Enabler), `US#-T#` (Task of the User Story) and `E##-T#` (Task of the Enabler).
    Tasks in Spec Kit's old format, numbered `T001`, `T002`…, are still recognized.

  It fails when:
  - a registered ID disappears (a dropped item keeps its title, marked `[REMOVED]`);
  - an existing ID is reused with a completely different text (word similarity below 0.4);
  - a retired number is used again for an active item;
  - an ID appears twice.
- **tasks.md structure**: checks the rules marked "(code)" in the `controls` preset's
  `rules/tasks-rules.md`.
  - Section order:
    - first `## Definition of Done`;
    - then any `## Platform epic:`, holding only enablers;
    - then one `## Epic:` of the feature, with every SC of spec.md and one `Verified by` each.
  - Content:
    - every enabler and story is inside an epic;
    - every epic, story and enabler has a `Description`;
    - correct heading levels and fixed task fields;
    - every FR of spec.md is in a story;
    - `[REMOVED]` items are reduced to their title.
  - Coverage and tests:
    - every AC (Acceptance Criterion) is covered by one task (a second task is only a warning);
    - the first step of every task is a test seen failing;
    - the coverage tables match `Covers`.
  - Dependencies:
    - only on enablers or earlier work;
    - every enabler enables at least one story.
  - Warnings, not blocking:
    - descriptions over 80 words;
    - task titles naming a file or saying "run …" / "esegui …";
    - feature enablers used by one story only.
  - Fixed phrases accepted in Italian and in English:
    - `Come <ruolo>, voglio <azione>.` / `As a <role>, I want <action>.`;
    - a first step with "test" and "falli…" / "fail".

The registry is updated only when the ID check has no errors. On error the agent fixes tasks.md
(spec.md only with the user's approval) and runs the checks again.

## Command line

```bash
python3 .specify/extensions/checks/scripts/run_checks.py            # both checks
python3 .specify/extensions/checks/scripts/run_checks.py --feature-dir specs/001-x --dry-run --json
python3 .specify/extensions/checks/scripts/check_ids.py             # IDs only
python3 .specify/extensions/checks/scripts/check_tasks.py           # tasks.md structure only
```

Exit codes: `0` all checks pass, `1` errors found, `2` usage or environment error.
From the AI agent: the `speckit.checks.run` command (in Claude Code `/speckit-checks-run`).

## Migrating from `ids`

```bash
specify extension remove ids
specify extension add --dev <path>/spec-kit-checks
```

The registry (`project-docs/plans/<feature>/ids.json`) does not change. The configuration file
is now `.specify/extensions/checks/checks-config.yml` (same `docs_dir` key).

## Tests

```bash
python3 -m unittest discover -s tests -v
```
