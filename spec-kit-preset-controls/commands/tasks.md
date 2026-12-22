---
description: Generate tasks.md as enablers and user stories with acceptance criteria, tasks and steps, ready to be validated before implementation.
handoffs:
  - label: Analyze For Consistency
    agent: speckit.analyze
    prompt: Run a project analysis for consistency
    send: true
  - label: Implement Project
    agent: speckit.implement
    prompt: Start the implementation in phases
    send: true
scripts:
  sh: scripts/bash/setup-tasks.sh --json
  ps: scripts/powershell/setup-tasks.ps1 -Json
  py: scripts/python/setup_tasks.py --json
---

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Pre-Execution Checks

**Check for extension hooks (before tasks generation)**:
- Check if `.specify/extensions.yml` exists in the project root.
- If it exists, read it and look for entries under the `hooks.before_tasks` key
- If the YAML cannot be parsed or is invalid, do not skip silently: tell the user that `.specify/extensions.yml` could not be read (include the parser error) and that no hooks were checked, including any mandatory (`optional: false`) hooks registered there, then continue normally
- Filter out hooks where `enabled` is explicitly `false`. Treat hooks without an `enabled` field as enabled by default.
- For each remaining hook, do **not** attempt to interpret or evaluate hook `condition` expressions:
  - If the hook has no `condition` field, or it is null/empty, treat the hook as executable
  - If the hook defines a non-empty `condition`, skip the hook and leave condition evaluation to the HookExecutor implementation
- For each executable hook, output the following based on its `optional` flag:
  - **Optional hook** (`optional: true`):
    ```
    ## Extension Hooks

    **Optional Pre-Hook**: {extension}
    Command: `/{command}`
    Description: {description}

    Prompt: {prompt}
    To execute: `/{command}`
    ```
  - **Mandatory hook** (`optional: false`):
    ```
    ## Extension Hooks

    **Automatic Pre-Hook**: {extension}
    Executing: `/{command}`
    EXECUTE_COMMAND: {command}

    Wait for the result of the hook command before proceeding to the Outline.
    ```
    After emitting the block above you MUST actually invoke the hook and wait for it to finish before continuing. Run it the same way you would run the command yourself in this agent/session (the invocation may differ from the literal `{command}` id shown above, e.g. a skills-mode agent runs it as `/skill:speckit-...` or `$speckit-...`). Emitting the block alone does not run the hook.
- If no hooks are registered or `.specify/extensions.yml` does not exist, skip silently

## Outline

1. **Setup**: run `{SCRIPT}` from repo root and parse FEATURE_DIR, TASKS_TEMPLATE_CONTENT,
   TASKS_TEMPLATE and AVAILABLE_DOCS (absolute paths). For single quotes in args use
   `'I'\''m Groot'` or double quotes.
2. **Read**: `.specify/presets/controls/rules/tasks-rules.md` (the rules this file must satisfy),
   spec.md, plan.md, `.specify/memory/constitution.md`, and the AVAILABLE_DOCS. Use plan, research,
   data-model, contracts and quickstart to decide the work and to cite them in `References`, never
   to copy their content.
3. **Existing tasks.md**: if FEATURE_DIR/tasks.md exists, and in any case if the registry
   `project-docs/plans/<feature-directory-name>/ids.json` exists, every ID in them is taken. A task
   that still applies keeps its ID and its checked steps, even if its title or position changes. A
   task that no longer applies keeps only its title with `[REMOVED]` before the ID. New tasks take
   the number after the highest ever used in their story or enabler.
4. **Stories**: one `## US#` per user story of spec.md, same ID, in priority order, with:
   - `Story:` one short sentence, "As a <role>, I want <action>.", e.g. "As a user, I want to add a
     task to the backlog."; the role is the actor named in the spec (user, admin, ...), not a
     description of a person; no "so that";
   - `Description:` 1–3 plain sentences for a reader outside the team, as a ticket description:
     what the user can do and why it matters, with no file, code or tool names; then, if useful,
     `Details:` with the main rules in short (`text at most 200 characters`);
   - `Out of scope:` only when a nearby behaviour belongs to another story or enabler: one line
     naming it with its ID, `completing (US2), deleting (US3)`;
   - `Acceptance criteria:` AC1…ACn from its acceptance scenarios, in order, each verifiable from
     outside the code; then, for every FR of the story that no scenario expresses (also from Edge
     Cases), one more AC with its source, `AC6 (FR-003): ...`, in the first story where the user
     meets that behaviour;
   - `Depends on:` the enablers and earlier stories it needs (every story or enabler that one of
     its tasks depends on), or `—`;
   - `Requirements:` the FRs it delivers. Every active FR of spec.md is in at least one story; a
     user-facing behaviour (for example the language of the labels) is never an enabler.
5. **Enablers**: `## E01`… only for technical work needed by more than one story (tooling, shared
   components), under the Epic before the stories; an enabler shared by several features (the
   project skeleton, a platform service) goes under a `## Platform epic: <title>` placed before the
   Epic, with a `- Description:` of what it builds and which features use it. Each enabler has a one-line
   `Description:` in plain sentences of what it builds and why the stories need it, optional
   `Details:` with technical names, and `Acceptance criteria:` that say when it is finished.
   Everything else goes under the story that uses it.
   - **Bootstrap from a boilerplate**: when research.md has `## Boilerplate bootstrap`, the project
     skeleton enabler (under the platform epic) starts from it. Its first task, "Start the project
     from the boilerplate", copies the Keep and Adapt rows, applies the Adapt changes and leaves out
     the Drop rows; its first step writes a smoke test of the started project (install, lint,
     test suite, local API) and sees it fail before the copy. A step of that task asks the user,
     once, to approve the files copied into `infrastructure/` and `scripts/` (listed with their
     Adapt changes), instead of one approval per file; its last step searches the project for the
     boilerplate's product name and finds none. The enablers then hold only the work
     the boilerplate does not already do: never a task that rebuilds something it provides
     (tooling, layers, test helpers, local API, infrastructure base). Stories add their modules
     following `## Boilerplate patterns`, referenced in `References`.
     Without that section (no boilerplate chosen, or a project that already has code) the
     enablers are written as usual and build what the stories need.
6. **Tasks** (`### US1-T1`…, `### E01-T1`…), with the fields of the template, in order:
   - one task per observable result for the user (not per file, not per layer, never a task that
     only writes tests or only wires), about one day of work at most;
   - `Covers` lists the ACs the task makes pass; every AC is covered by exactly one task, which
     writes its end-to-end test in its first step;
   - the first step writes the task's tests and sees them fail (end-to-end for its ACs, then unit
     and integration); writing a test and making it pass are steps of the same task;
   - steps: tests first, seen failing (e.g. "Test E2E per AC1, visti fallire"), then
     implementation; each step a short title (under 15
     words) with, when needed, one nested `- Description:` line written as a sub-task ticket: 1–2
     plain sentences on what to do and why, then `Files:` with the paths; precise
     enough to implement without guessing, without copying versions, configurations or field lists
     from plan, research, data-model or contracts.
7. **Definition of Done and Epic**: first the Definition of Done, once: tests first (cite the
   constitution section), the
   quality gates of plan.md § Verification in one line each, every AC passing its acceptance test,
   no unapproved change to spec, plan or contracts. Never write it as a task. Release checks of
   plan.md § Verification that need real work (a migration, a flag) become tasks of the story that
   ships them; checks that are only verification join the Definition of Done. Then the Epic,
   `## Epic: <feature title>`, parent of every story and feature enabler: `- Description:` 2–4
   sentences on the whole feature (what it delivers and for whom, main rules, out of scope), from
   spec.md, then `- Success criteria:` with every active SC of spec.md in short (`  - SC-001: ...`),
   each with one nested `    - Verified by:` line: the tasks whose tests show it (an SC that needs
   its own work, such as performance or load, is also named by ID in those tasks' `Done when`, with
   the test that measures it), or `manual: <how>` when no test can show it. Never turn an SC into
   an AC. Order of the file: Definition of Done, platform epics with their enablers, the Epic with
   its enablers and stories. Labels, IDs and headings stay as written in the
   template.
8. **Coverage**: end every story with its `**Coverage**:` table, AC × active task.
9. **Write** FEATURE_DIR/tasks.md with TASKS_TEMPLATE_CONTENT as the structure (older setup
   scripts: read TASKS_TEMPLATE). Remove every placeholder and the example `[REMOVED]` line.
10. **Self-check**: go through every rule of `tasks-rules.md` and fix tasks.md before continuing.

## Mandatory Post-Execution Hooks

**You MUST complete this section before reporting completion to the user.**

Check if `.specify/extensions.yml` exists in the project root.
- If it does not exist, or no hooks are registered under `hooks.after_tasks`, skip to the Completion Report.
- If it exists, read it and look for entries under the `hooks.after_tasks` key.
- If the YAML cannot be parsed or is invalid, do not skip silently: tell the user that `.specify/extensions.yml` could not be read (include the parser error) and that no hooks were checked, including any mandatory (`optional: false`) hooks registered there, then continue to the Completion Report.
- Filter out hooks where `enabled` is explicitly `false`. Treat hooks without an `enabled` field as enabled by default.
- For each remaining hook, do **not** attempt to interpret or evaluate hook `condition` expressions:
  - If the hook has no `condition` field, or it is null/empty, treat the hook as executable
  - If the hook defines a non-empty `condition`, skip the hook and leave condition evaluation to the HookExecutor implementation
- For each executable hook, output the following based on its `optional` flag:
  - **Mandatory hook** (`optional: false`) — **You MUST emit `EXECUTE_COMMAND:` for each mandatory hook**:
    ```
    ## Extension Hooks

    **Automatic Hook**: {extension}
    Executing: `/{command}`
    EXECUTE_COMMAND: {command}
    ```
    After emitting the block above you MUST actually invoke the hook and wait for it to finish before continuing. Run it the same way you would run the command yourself in this agent/session (the invocation may differ from the literal `{command}` id shown above, e.g. a skills-mode agent runs it as `/skill:speckit-...` or `$speckit-...`). Emitting the block alone does not run the hook.
  - **Optional hook** (`optional: true`):
    ```
    ## Extension Hooks

    **Optional Hook**: {extension}
    Command: `/{command}`
    Description: {description}

    Prompt: {prompt}
    To execute: `/{command}`
    ```


## Completion Report

Output the path of tasks.md and:

- enablers: ID, title, stories enabled;
- for each story: number of ACs and tasks, and its coverage table;
- **ACs added from requirements** (not from acceptance scenarios), listed apart so the user can
  check them: `US1 AC6 ← FR-003`;
- FR coverage: `FR-### → US#`;
- IDs added, IDs marked `[REMOVED]` (when tasks.md existed before);
- the result of `/speckit-checks-run` (mandatory hook above): if it reports errors, fix tasks.md as
  it says and run it again before reporting.

When the command leaves something for the user to approve (a change to spec, plan or contracts, the bootstrap files, new or dropped work, the Developer approval), answer in chat as usual and also write `proposal/README.md` at the project root, as the constitution's Proposals principle says.

Context for task generation: {ARGS}

## Done When

- [ ] tasks.md written with Definition of Done, Epic (and any platform epic), enablers, stories, tasks and coverage tables
- [ ] every rule of `tasks-rules.md` satisfied and the checks hook passing
- [ ] Completion Report given, with the ACs added from requirements listed apart
