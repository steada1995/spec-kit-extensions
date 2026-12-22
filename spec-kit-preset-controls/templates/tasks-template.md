# Tasks: [FEATURE NAME]

**Spec**: [spec.md](./spec.md) · **Plan**: [plan.md](./plan.md)

Levels: the feature is the Epic (`## Epic:`), which owns all its stories `## US#`, its enablers
`## E##` and their tasks; an enabler shared by several features goes in a separate
`## Platform epic:`, before the Epic. In the tracker (e.g. Jira): `## Epic:` and
`## Platform epic:` → Epic; `## US#` (user story) and `## E##` (enabler) → Story; `### ...` → Task;
`- [ ]` → Sub-task. A task is *to do* if no step is checked, *in progress* if some are, *done* if
all are and its "Done when" holds. Rules: `.specify/presets/controls/rules/tasks-rules.md`.

## Definition of Done

Applies to every story and enabler of every epic; it never becomes a task.

- Tests written before the code and seen failing ([constitution section]).
- [One line per quality gate of plan.md § Verification, e.g. "Smoke, unit, integration and e2e
  tests pass; lint with 0 errors and 0 warnings; the build exits with 0"].
- Every acceptance criterion of the story passes its acceptance test.
- No change to spec.md, plan.md or contracts/ without the user's approval.

## Platform epic: [Title, only if an enabler serves several features, e.g. "Project platform"]

- Description: [1–3 sentences: what the shared enablers build and which features use them]

## E01 [Shared result, e.g. "Project skeleton that starts and can be tested"]

- Description: [1–3 plain sentences for a reader outside the team: what the enabler builds and why the stories need it]
- Details:
  - [optional: short technical points, file or tool names]
- Out of scope: [optional: work that belongs to the stories, e.g. "no feature behaviour"]
- Needed for: [what it makes possible and for which stories]
- Acceptance criteria:
  - [condition verifiable without reading the code]

### E01-T1 [Verb + observable result]

- Goal: [one sentence: what exists or works at the end]
- Enables: US1, US2
- Depends on: —
- References: [plan.md § Project Structure; research.md R3]
- Done when:
  - [condition verifiable without reading the code]
- Steps:
  - [ ] [short title: the test first, seen failing]
    - Description: [optional: 1–2 sentences for a ticket, what to do and why. Files: `path`.]
  - [ ] [short title: implementation]
    - Description: [optional: files and details]

## Epic: [Feature title]

- Description: [2–4 sentences on the whole feature: what it delivers and for whom, the main rules, what is out of scope. The details stay in spec.md and plan.md.]
- Success criteria:
  - SC-001: [each success criterion of spec.md, in short]
    - Verified by: [US1-T1, US2-T1: the tasks whose tests show it]
  - SC-002: [a usage or business metric that no test can show]
    - Verified by: manual: [how the user checks it, e.g. quickstart.md scenario 1]

## US1 [Story title] (P1)

- Story: As a [role of the spec, e.g. user, admin], I want [action, e.g. to add a task to the backlog].
- Description: [1–3 plain sentences for a reader outside the team: what the user can do and why it matters]
- Details:
  - [optional: the main rules in short, e.g. "text at most 200 characters"]
- Out of scope: [optional: what belongs to another story or enabler, e.g. "completing (US2), deleting (US3)"]
- Depends on: E01
- Requirements: [FR-001, FR-002]
- Acceptance criteria:
  - AC1: [acceptance scenario 1 of the spec, verifiable from outside]
  - AC2: [acceptance scenario 2]
  - AC3 (FR-003): [requirement that no scenario expresses]

### US1-T1 [Verb + observable result, e.g. "Add items to the list"]

- Goal: [one sentence: what the user can do at the end]
- Covers: AC1, AC2
- Depends on: E01
- References: [contracts/ui.md § ...; data-model.md § ...]
- Done when:
  - [condition verifiable without reading the code]
- Steps:
  - [ ] E2E tests for AC1 and AC2, seen failing
    - Description: [optional, e.g. "Write one end-to-end test per AC through the page; they fail because the feature is missing. Files: `spec/e2e/us1.spec.js`."]
  - [ ] [unit/integration tests, seen failing]
    - Description: [optional]
  - [ ] [implementation]
    - Description: [optional: files and details]

### [REMOVED] US1-T2 [Title of a task no longer needed; its ID is never reused]

### US1-T3 [Verb + observable result]

- Goal: [one sentence]
- Covers: AC3
- Depends on: US1-T1
- References: [plan.md § ...]
- Done when:
  - [condition verifiable without reading the code]
- Steps:
  - [ ] E2E test for AC3, seen failing
  - [ ] [implementation]

**Coverage**:

| AC | US1-T1 | US1-T3 |
| --- | --- | --- |
| AC1 | ✓ | |
| AC2 | ✓ | |
| AC3 | | ✓ |
