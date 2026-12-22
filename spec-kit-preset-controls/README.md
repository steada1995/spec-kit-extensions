# Controls & Levels preset

Spec Kit preset (`controls`) that turns tasks.md into enablers and user stories with acceptance
criteria, tasks and steps that you validate before implementation, and adds the plan's Verification
section and implementation rules. Works with Spec Kit `>=1.4.0,<1.5.0` and depends on the `checks`
extension (`../spec-kit-checks`). The principles themselves are in the `base` preset.

Requirements: `python3` >= 3.9 on PATH, for the `checks` scripts, with PyYAML, for the composition
of `append`/`wrap` templates.

| Contribution | Type | Strategy | Effect |
| --- | --- | --- | --- |
| `tasks-template` | template | replace | Definition of Done, `## Epic:` of the feature with success criteria (each with `Verified by`) as parent of its enablers `E01` (Enabler) and stories `US1` (User Story) with AC (Acceptance Criterion), optional `## Platform epic:` for shared enablers, tasks `US1-T1` (Task 1 of User Story 1) with fixed fields, steps, coverage tables |
| `speckit.tasks` | command | replace | Generates that structure; rules in `rules/tasks-rules.md` |
| `plan-template` | template | append | `## Verification` section in plan.md |
| `speckit.plan` | command | wrap | Constitution Check with one row per principle; Verification filled; `tech-context.md` read, or written when missing; patterns per stack from the reference boilerplate; JSON Schemas of each endpoint in `contracts/schemas/inputs/`, `outputs/` and `errors/` |
| `speckit.implement` | command | wrap | Task by task through its steps, Definition of Done and stop at the end of each story or enabler, no silent doc changes |
| `speckit.converge` | command | wrap | Remaining work added as tasks of the right story or enabler |
| `speckit.constitution` | command | wrap | The instruction file of the project's AI agent as context; one line per principle |

`speckit.tasks` and `tasks-template` use `replace` because the core rules (one line per task, numbered `T001`, `T002`…,
Setup/Foundational phases) contradict the new structure: Spec Kit changes to those two files must
be merged by hand when Spec Kit is updated (`speckit_version` is pinned to 1.4.x).

## tasks.md in short

```markdown
## Epic: To-do list
- Description: A personal to-do list in the browser: add, complete and delete items.
- Success criteria:
  - SC-001: an item is added in under 5 seconds
    - Verified by: manual: scenario 1 of quickstart.md, timed by the user

## US1 Add an item to the list (P1)
- Story: As a user, I want to add an item to my list.
- Description: a text field and an Add button; the text is trimmed and must be 1–200 characters.
- Out of scope: completing (US2), deleting (US3)
- Requirements: FR-001, FR-002
- Acceptance criteria:
  - AC1: on an empty list, adding "Buy milk" shows one item, not completed
  - AC6 (FR-003): a text longer than 200 characters is not added

### US1-T2 Validate and add an item
- Goal: ...
- Covers: AC1, AC6
- Depends on: US1-T1
- References: contracts/ui.md § Messages
- Done when:
  - ...
- Steps:
  - [ ] Unit tests of the validation, seen failing
    - Description: `spec/unit/items.test.js`: blank, 200 and 201 characters
  - [ ] Validation and add logic
    - Description:
```

A task's status comes from its steps (none checked = to do, some = in progress, all = done). A
dropped task keeps only its title: `### [REMOVED] US1-T3 Title`. Full rules:
[rules/tasks-rules.md](rules/tasks-rules.md).

## Project technical context (optional)

`.specify/memory/tech-context.md` describes what every feature shares (stack, infrastructure,
integrations, environments, non-functional targets). `/speckit-plan` uses it as the default for
the Technical Context; when it is missing, the plan writes it from the first feature and proposes it
for approval (`proposal/README.md`). Precedence, strongest first: the constitution, the input of the command,
`tech-context.md`. When the plan departs from it, it says so in research.md; a conflict between the command
input and the constitution stops the plan and asks the user.

## Reference boilerplate (optional)

`/speckit-plan` asks whether to use a boilerplate and which one to take its patterns from: a local path or the URL of a
git repository (optional `@<branch or tag>`). The default is `~/projects/boilerplate-serverless`;
`no` means no boilerplate: the plan and the tasks are written as usual, with the skeleton built from scratch. A path or URL written in the command input is used without asking; "no boilerplate" written there skips the question. A URL is cloned
(depth 1) into `.specify/cache/boilerplate/` (git-ignored) and updated on the next run. The plan
reads it without changing it and, for each area the feature touches, records structure, paradigm,
stack and an example path in research.md (`## Boilerplate patterns`). Precedence: constitution,
command input, `tech-context.md`, boilerplate.

In a project without code yet, the plan also writes `## Boilerplate bootstrap` in research.md:
every top-level item of the boilerplate as Keep, Adapt (what changes) or Drop (why). `/speckit-tasks`
then writes a first task "Start the project from the boilerplate" in the project skeleton
enabler, and the enablers hold only what the boilerplate does not already do.
`/speckit-implement` copies the boilerplate with `rsync` (no `.git`, `node_modules`, `.env*`, Drop rows; the
project's `.specify/`, the AI agent's files and folders and `.devcontainer/` are never overwritten) and stops if it cannot
read the source.

Deploys and actions on shared environments follow the deploy rules among the project's rule files
(a `deploy.md` file or a `deploy/` folder; for Claude Code `.claude/rules/deploy*`).

## AI agents

The commands read the project's AI agent from `"integration"` in `.specify/integration.json`
(written by `specify init --ai <agent>`) and use its instruction file, rule files and folders, as
listed in [rules/agents.md](rules/agents.md): for example `CLAUDE.md` and `.claude/rules/` with
Claude Code, `.github/copilot-instructions.md` and `.github/instructions/` with Copilot,
`AGENTS.md` and `.agents/rules/` for an agent not listed. A new agent is a new row there.

## Install

```bash
specify extension add --dev ./spec-kit-checks
specify preset add --dev ./spec-kit-preset-controls
specify preset add --dev ./spec-kit-preset-base
specify preset resolve tasks-template
specify preset resolve speckit.tasks
```

In a non-empty repository `specify init --here` asks before merging; `--force` skips the question.
The constitution is never rewritten on install: run `/speckit-constitution` again afterwards.

Existing tasks.md files in the old format are left as they are and are not structure-checked.
