---
description: Execute tasks.md one enabler or user story at a time, checking steps, stopping for review, with no silent changes to spec, plan or contracts.
---

## Preset rules: controls (read before the core instructions)

These rules come from the `controls` preset. Where they conflict with the core instructions below,
these rules win.

When the command leaves something for the user to approve (a change to spec, plan or contracts, the bootstrap files, new or dropped work, the Developer approval), answer in chat as usual and also write `proposal/README.md` at the project root, as the constitution's Proposals principle says.

### I1. Reading tasks.md

tasks.md is organised as enablers (`## E01`) and user stories (`## US1`), each with tasks
(`### US1-T2`) whose steps are checkboxes. Read `.specify/presets/controls/rules/tasks-rules.md`.

- This replaces the core phases (Setup, Tests, Core, Integration, Polish) and the `T###` lines: the
  unit of work is the task, executed through its steps in order.
- Skip sections and tasks marked `[REMOVED]`.
- Status comes from the steps: no step checked = to do, some = in progress, all = done. Resume from
  the first unchecked step.
- Order: platform epic enablers first, then the Epic's enablers, then its stories, in file order;
  inside a section, tasks in file order, after
  their `Depends on`. One task at a time: never run tasks in parallel, even if the core
  instructions below mention `[P]` tasks.
- The `References` of a task are where the details are: read those sections before the steps. A
  step's nested `- Description:` line belongs to that step; check only the step's own box.
- `Out of scope` of a story or enabler names work that belongs elsewhere: do not do it there.

### I2. Executing a task

- Steps in order; tests are written first and seen failing before the implementation.
- Check a step (`- [x]`) as soon as it is done. Never add a checkbox to a task title.
- A task is done when all its steps are checked **and** every `Done when` condition holds: verify
  each one and say how in the report.
- **Starting from the boilerplate** (the task "Start the project from the boilerplate"): copy from
  the source written in research.md `## Boilerplate bootstrap`, following its table row by row.
  - Local folder: copy from it; a URL: from `.specify/cache/boilerplate`, cloned or updated as the
    plan does. If the source cannot be read (for example inside a container that does not mount
    it, or without network), stop and tell the user; never rebuild the skeleton by hand instead.
  - Copy with `rsync -a` (or `tar` with the same exclusions if rsync is missing) excluding `.git/`, `node_modules/`, `.env*`, build and test output, and the
    Drop rows; never overwrite the project's `.specify/`, the files and folders of its AI agents (`.specify/presets/controls/rules/agents.md`),
    `.devcontainer/`, `.vscode/` or `.gitignore`.
  - Before writing into `infrastructure/` or `scripts/`, show the user, in one message, every file
    that goes there with its Adapt changes and wait for one approval of the whole set: this
    approval stands for the per-file approval of the project's deploy rules, for this copy only.
  - Then apply the Adapt changes, install, and run the smoke test and the copied test suite.
  - Search the project (outside `node_modules/` and build output) for the boilerplate's product
    name; any hit left is an Adapt row still to apply.
  - In the report list what was copied, adapted and left out, and the boilerplate commit for a URL.

### I3. Scope and checkpoints

- If the user input names sections or tasks (e.g. `US2`, `E01`, `US1-T3`), execute only those.
- Otherwise **stop at the end of each enabler and each story**. Before stopping, check the
  Definition of Done at the top of tasks.md for that section (it is never a task): run the quality
  gates it lists and report the result of each.
- When you stop, still run the Mandatory Post-Execution Hooks below, then give the Completion Report
  for the work done so far and wait for the user.
- After the last story, **verify the Epic** as each story verifies its ACs: run the whole test
  suite again, then go through every `SC-###` under `## Epic:` → `Success criteria` and its
  `Verified by` line:
  - tasks: those tasks are done and their tests pass in this run; for an SC named in a task's
    `Done when`, show the measured value against the target;
  - `manual:`: do not judge it; list it for the user with how to check it.
  Report one row per SC (`SC | Verified by | result: pass, fail or to check by the user`). A
  failing SC is not fixed silently: report it and stop.
- Then ask the user to review the feature (plan.md § Verification → Developer approval) with that
  table. Only the user approves the Epic; never declare the feature accepted yourself.

### I4. No silent changes to spec, plan or contracts

If the implementation needs to differ from spec.md, plan.md or `contracts/`: stop before writing that
code, show what differs, why and the exact change to the document, and wait for the user. After
approval, update the document and the code together. Never edit these files otherwise.

### I5. New or dropped work

- A task that emerges during implementation is added under the story or enabler it belongs to,
  with all the fields of `tasks-rules.md` and the number after the highest ever used there (see
  `project-docs/plans/<feature>/ids.json`), before you work on it. Add its column to the story's
  coverage table.
- A task that is no longer needed keeps only its title, marked `### [REMOVED] US1-T3 Title`; never
  delete it or reuse its ID.

### I6. Deploys

Deploys and actions on shared environments only as allowed by the project's
deploy rules (`deploy.md` or `deploy/` among the rule files of its AI agent, `.specify/presets/controls/rules/agents.md`). Without them, no deploy: leave it to the developer.

---

{CORE_TEMPLATE}

---

## Preset checks: controls (run before the Completion Report)

1. **Scope**: tasks done (all steps checked, `Done when` verified), where you stopped, next section.
2. **Definition of Done**: for each finished story or enabler, each DoD line → result.
   After the last story, also the Epic verification table (one row per SC).
3. **Documents**: run `git status --short -- <FEATURE_DIR>` and list every change to spec.md,
   plan.md or `contracts/`, each with the user approval it comes from. A change without approval:
   report it and stop.
4. **New tasks**: list tasks added or marked `[REMOVED]` during this run.
5. **Checks**: the `after_implement` hook `speckit.checks.run` is mandatory. If it reports errors,
   fix tasks.md as it says and run it again before reporting.
