---
description: Assess the codebase against spec, plan and tasks, then add the remaining work to tasks.md as tasks of the right story or enabler.
---

## Preset rules: controls (read before the core instructions)

These rules come from the `controls` preset. Where they conflict with the core instructions below,
these rules win.

When the command leaves something for the user to approve (a change to spec, plan or contracts, the bootstrap files, new or dropped work, the Developer approval), answer in chat as usual and also write `proposal/README.md` at the project root, as the constitution's Proposals principle says.

### C1. Where the new tasks go

tasks.md is organised as enablers (`## E01`) and user stories (`## US1`) with tasks (`### US1-T2`);
follow `.specify/presets/controls/rules/tasks-rules.md`. This replaces step 7 of the core
instructions (the `## Phase N: Convergence` section and the `- [ ] T042` lines):

- Each finding becomes a task with every field of the rules, under the story whose AC or FR it traces
  to (`US1/AC2` → US1; an FR → the story whose `Requirements` lists it). A finding that serves more
  than one story and no single AC goes under an existing enabler, or a new one if none fits.
- Its ID is the number after the highest ever used in that story or enabler (tasks.md and
  `project-docs/plans/<feature>/ids.json`); IDs are never reused or renumbered.
- `Covers` names the ACs it fixes, even if a done task already covers them (the checks warn, which
  is expected here); its first step is a test that shows the gap, seen failing. If the gap is an
  FR that no AC expresses, first add the AC to the story (`AC7 (FR-009): ...`), then cover it.
- Add the task's column to the story's coverage table.
- Put the finding's source and gap type in `Goal`, e.g. "... (FR-003, partial)". Constitution
  violations come first.
- Existing tasks, steps and checkboxes are never changed. A task made obsolete by a finding is
  reported, not removed.

### C2. Report

In the Completion Report list the tasks added, per story or enabler, with the finding they come
from, and recommend implement for those sections only.

---

{CORE_TEMPLATE}

---

## Preset checks: controls (run before the Completion Report)

1. **Checks**: the `after_converge` hook `speckit.checks.run` is mandatory. If it reports errors,
   fix tasks.md as it says and run it again before reporting.
