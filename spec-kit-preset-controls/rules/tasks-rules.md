# tasks.md rules (preset: controls)

Rules for generating, changing and validating tasks.md. Rules marked **(code)** are also checked by
the `speckit.checks.run` command after tasks, implement and converge; the others are checked by the agent before
reporting and by the reviewer.

## Format

- Fixed heading levels **(code)**: `##` = Definition of Done, `Epic: <feature title>`,
  `Platform epic: <title>`, enabler (`E01`) or story (`US1`); `###` = task (`US1-T2`, `E01-T1`);
  `- [ ]` = step. No other `##` or `###` headings.
- Epics **(code)**: the feature is the Epic, `## Epic: <feature title>`, once per file. Every
  enabler and story written after it belongs to it, with their tasks. An enabler shared by several
  features (e.g. the project skeleton) belongs to a `## Platform epic: <title>` of its own, placed
  before the Epic; a platform epic holds only enablers, at least one, and never a story.
- Metadata is always one line `- Key: value`; lists under a key are indented `  - item` **(code)**.
- Story fields: `Story`, `Description`, `Details` (optional), `Out of scope` (optional), `Depends on`, `Requirements`,
  `Acceptance criteria`. Enabler fields: `Description`, `Details` (optional), `Out of scope` (optional), `Needed for`, `Acceptance criteria`.
- Story task fields, exactly in this order **(code)**: `Goal`, `Covers`, `Depends on`,
  `References`, `Done when`, `Steps`. Enabler tasks use `Enables` instead of `Covers`.
- IDs are unique and stable **(code)**: a task is numbered after the highest number ever used in its
  story or enabler; an ID is never reused or renumbered. A dropped item keeps only its title with
  `[REMOVED]` before the ID: `### [REMOVED] US1-T3 Title`, `## [REMOVED] E02 Title`.
- Order **(code)**: `## Definition of Done` once, then any platform epic with its enablers, then
  the Epic with the feature's enablers and stories. The Definition of Done applies to every story
  and enabler of every epic and is never repeated as a task (no "run the tests" or "check lint"
  tasks).
- Field labels, IDs, `[REMOVED]`, `Verified by` and the headings above are never translated: the
  checks read them. Where a fixed phrase (the `Story` form, the first step of a task, `manual:`)
  is not in a form the checks accept, their error shows the accepted ones.

## Descriptions

- `## Epic:` `- Description:` 2–4 sentences on what the feature delivers and for whom, its main
  rules and what is out of scope **(code: title and Description present)**. Then
  `- Success criteria:` lists every active `SC-###` of spec.md in short, `  - SC-001: ...`
  **(code: all and only active SCs)**: they are the criteria of the Epic. The Definition of Done
  stays the same for every story and enabler.
- `## Platform epic:` `- Description:` what the shared enablers build and which features use them
  **(code: title and Description present; no Success criteria)**.
- Each SC has one nested line saying how it is verified once all stories are done, like the AC of
  a story **(code: exactly one, tasks exist and are active)**:
  - `    - Verified by: US1-T3, US2-T1`: the tasks whose tests show it. An SC already expressed by
    ACs names the tasks covering them; an SC that needs work of its own (performance, load,
    security) is named by ID in the `Done when` of those tasks, with the test that measures it
    **(code: warning when a task names an SC it does not verify)**.
  - `    - Verified by: manual: <how>`: only when no automated test can show
    it (a usage or business metric); say how the user checks it, e.g. a quickstart.md scenario.
  - An SC never becomes an AC: ACs come from the scenarios and FRs of a story.
- `Description:` of a story or enabler: one line of 1–3 plain sentences for a reader outside the
  team (it becomes the ticket description): what the user can do, or what the enabler builds, and
  why. No file, code or tool names **(code: present; warning when it is not full sentences or
  names code)**.
- `Details:` optional list under the Description with the main rules in short and technical
  names (`text at most 200 characters`, `pnpm test`); it becomes a list in the ticket.
- `Out of scope:` optional, one line naming the work that belongs to another story or enabler,
  with its ID: `completing (US2), deleting (US3)`. It tells the agent where the story stops; it is
  not repeated in the Description **(code: not empty when present)**.
- Short: under 80 words each **(code: warning)**; no field lists, versions or configuration.

## Story

- Stories are the user stories of spec.md, same ID (`US1`), in the spec's priority order.
- `Story: As a <role>, I want <action>.`: one short sentence, e.g. `As a user, I want to add a task
  to the backlog.` The role is the actor of the spec (user, admin, ...), never a description of a
  person; no "so that": the
  details go in `Description` **(code: form; warning over 20 words)**.
- Acceptance criteria `AC1…ACn`, verifiable from outside the code **(code: present, unique)**:
  first one per acceptance scenario of the spec, in the same order; then one per requirement of the
  story that no scenario expresses, with its source: `AC6 (FR-003): ...`.
- `Requirements` lists the FRs the story delivers; every active FR of spec.md is in at least one
  story **(code)**.
- Every AC is covered by a task **(code)**, normally exactly one: the task that writes its
  end-to-end test and makes it pass. A second task covers it only to fix a gap found by converge
  **(code: warning)**. Tasks are observable results, never "write the tests" or "wire everything".
- Releasable alone: its `Depends on` lists only enablers and stories written before it, or `—`
  **(code)**. A task that depends on work of another story or enabler requires that story or
  enabler in the `Depends on` of its own story **(code)**.
- Work is done one task at a time, in file order after its `Depends on`: there is no parallel
  execution, so tasks and stories have no `Parallel` field.
- The story ends with the `**Coverage**:` table, AC × active task, `✓` where the task covers the AC
  **(code: matches Covers)**.

## Enabler

- Technical work needed by more than one story (tooling, shared components), under the Epic before
  the stories. Work used by one story belongs under that story **(code: warning)**.
- An enabler shared by several features (the project skeleton, a platform service) goes under a
  `## Platform epic:` instead; there it may enable a single story of this feature **(code: no
  warning)**.
- `Needed for:` says what it makes possible; `Acceptance criteria:` lists the conditions that say it
  is finished, verifiable without reading the code **(code)**. They are not numbered: no task covers
  them, the enabler's tasks together satisfy them.
- Its tasks list the stories they enable (`Enables: US1, US2`); an enabler that enables no story is
  removed **(code)**.
- Stack, versions and configuration stay in plan.md and research.md: the enabler references them.
- With a `## Boilerplate bootstrap` in research.md, the project skeleton enabler starts with the
  task "Start the project from the boilerplate" (copy Keep and Adapt rows, apply Adapt, leave out
  Drop), with one approval of the user for all the files of `infrastructure/` and `scripts/` and a
  final search for the boilerplate's product name; no enabler task rebuilds what the boilerplate
  already provides.

## Task

- Title = verb + observable result, never a file name **(code: warning)**.
- A story task covers at least one AC; an enabler task enables at least one story; a task that does
  neither is removed **(code)**.
- `Done when` conditions are verifiable without reading the code **(code: present)**.
- Size of one reviewable pull request: about one day of work at most.
- `Depends on`: `—`, enablers, or tasks and stories written before it **(code)**.
- `References` points to sections of spec, plan, research, data-model, contracts or constitution;
  their content is never copied (no versions, configurations or field lists).
- Steps: the first step writes the task's tests and sees them fail **(code: first step mentions a
  failing test, e.g. `Test E2E per AC1, visti fallire`)**: end-to-end for the ACs it covers, unit
  and integration for its logic. Then the implementation. Precise enough to implement without
  guessing.
- Each step is a short title (under 15 words **(code: warning)**) with, when needed, one nested
  `- Description:` line that becomes the sub-task ticket: 1–2 plain sentences on what to do and
  why, then the files after `Files:`. The line may be empty or left out **(code: at most one per
  step; warning when it does not start as a sentence or does not end with a period)**.
