---
description: Execute the implementation planning workflow using the plan template to generate design artifacts, with a Constitution Check per principle, a filled-in Verification section and the patterns of the reference boilerplate.
handoffs:
  - label: Create Tasks
    agent: speckit.tasks
    prompt: Break the plan into tasks
    send: true
  - label: Create Checklist
    agent: speckit.checklist
    prompt: Create a checklist for the following domain...
---

## Preset rules: controls (read before the core instructions)

These rules come from the `controls` preset. Where they conflict with the core
instructions below, these rules win.

When the command leaves something for the user to approve (a change to spec, plan or contracts, the bootstrap files, new or dropped work, the Developer approval), answer in chat as usual and also write `proposal/README.md` at the project root, as the constitution's Proposals principle says.

### P1. Constitution Check, one row per principle

Fill the Constitution Check of plan.md with one row for **every** principle of
`.specify/memory/constitution.md` (each core principle, and each rule line of the sections added by
presets, such as Base Principles): principle, how this plan satisfies it, PASS / FAIL / N/A with the reason. A principle
scoped to a technology ("Node.js projects: ...") is N/A only when the plan does not use it.

- A FAIL stops the plan: change the design, or ask the user whether it is an intended exception; an
  accepted exception goes in Complexity Tracking and research.md with its reason.
- Repeat the check after Phase 1 design, on the same rows.

### P2. Verification section

The plan template ends with a `## Verification` section (added by this preset).
Fill every item with concrete content for this feature:

- **Tests**: per user story, what each test type required by the constitution covers.
- **Quality gates**: the checks that must pass (lint, build, ...); no code review or security review for now.
- **Release checks**: migrations, flags, rollback, monitoring. Deploys and
  actions on shared environments only as allowed by the project's
  deploy rules (`deploy.md` or `deploy/` among the rule files of its AI agent, `.specify/presets/controls/rules/agents.md`).
- **Developer approval**: what the developer reviews before accepting the feature.

An item that truly does not apply is written as `N/A: <reason>`, never left as a
placeholder. Remove the `ACTION REQUIRED` comment once the section is filled.

### P3. Project technical context

Before filling the Technical Context, read `.specify/memory/tech-context.md` if it exists. It
describes what every feature shares (stack, infrastructure, integrations, environments,
non-functional targets).

Precedence, strongest first: the constitution, the user input of this command, `tech-context.md`.

- Use the values of `tech-context.md` as the defaults for the Technical Context
  and the research; do not mark as `NEEDS CLARIFICATION` what it already
  answers.
- The user input wins over `tech-context.md` for this feature. Any choice that
  differs from it is a deviation: record it in research.md with the reason.
- If the user input conflicts with the constitution, do not
  pick silently: stop and ask whether it is an intended exception. If the user
  confirms, record the exception in research.md with the reason.
- Do not copy the file into plan.md: reference it
  (`See .specify/memory/tech-context.md`) and write only what is specific to
  this feature.
- If `tech-context.md` does not exist (usually the first feature), write it at the end of the plan
  from this plan's Technical Context, research and Verification: only what the next features share
  (stack, infrastructure, integrations, environments, non-functional targets, test tools), never
  what is specific to this feature. It is a proposal: list it in `proposal/README.md` and in the
  Completion Report, and change it as the user asks.
- If it exists and this plan changes something every feature shares (a new service, a new target),
  propose the update the same way; never change it without the user's approval.

### P4. Input, output and error schemas in their own files

In Phase 1, write the JSON Schemas (draft 2020-12) of the endpoints in three folders under
`contracts/schemas/`:

- `inputs/<name>.schema.json`: one per endpoint with a body, path parameters or query parameters,
  with `additionalProperties: false`, ready to be copied into the endpoint's own validation (e.g.
  the `schema.json` of a Lambda). Endpoints with the same input (e.g. `GET`, `PATCH` and `DELETE
  /v1/event/{id}`, all with only the `id` path parameter) share one file (`event-path.schema.json`);
  an endpoint with more input (the `PATCH` body) has its own file.
- `outputs/<name>.schema.json`: one per endpoint that returns a body on success.
- `errors/<name>.schema.json`: the error bodies. Errors with the same shape share one file (e.g.
  `errors/error.schema.json`); a separate file only for an error with its own fields.

Then:

- `contracts/openapi.yaml` (or the contract file of the endpoints) references them with `$ref`:
  each schema is defined once, never repeated inline in `components/schemas`.
- `contracts/README.md` lists every schema with its routes (a shared schema under every route that uses it) and what it describes (input body,
  path or query; output with its status; errors with their statuses); an endpoint without input
  or without a response body says so there.
- `data-model.md` has a `Schemas` section linking each input and output schema to the entities
  it writes or returns.

A feature without endpoints writes no schema and says why in the Completion Report.

### P5. Reference boilerplate: patterns per stack

The boilerplate is optional. Before the Technical Context, ask the user whether to use one,
with three choices:

> Do you want to start from a reference boilerplate?
> 1. Yes, the default one: `~/projects/boilerplate-serverless` (enter)
> 2. Yes, another one: local path or URL of the git repository (optional `@<branch or tag>`)
> 3. No boilerplate

- An empty answer, "1", "yes" or "default" (or the same in the user's words) means the default path.
- If the input of this command already names a boilerplate path or URL, use it without asking;
  if it says not to use one ("no boilerplate"), skip without asking.
- "3" or "no": skip this rule. research.md says "No reference boilerplate: chosen by
  the user" and has no `## Boilerplate patterns` nor `## Boilerplate bootstrap`; the plan is
  designed as usual from the constitution, the user input and `tech-context.md`, and the tasks
  build the project skeleton from scratch.

The answer is the `Source`: a local folder, or the URL of a git repository with an optional
`Ref` after `@`.

1. **Get it, read-only.**
   - Local folder: read it where it is (expand `~`). If the folder does not exist, say so and ask
     again (another source, or no boilerplate).
   - URL: clone it with `git clone --depth 1 [--branch <Ref>] <Source> .specify/cache/boilerplate`;
     if that folder already holds the same repository, update it with `git -C
     .specify/cache/boilerplate pull --ff-only` instead. Make sure `.specify/cache/` is in
     `.gitignore`. If the clone or the update fails, tell the user why and ask again
     (another source, or `no`).
   - Never modify the boilerplate, never run its scripts, never read its secrets (`.env*`, keys).
     Skip `node_modules/`, `.git/`, build output and lock files.
2. **Extract the patterns of the stack this feature uses.** Start from its `CLAUDE.md`, README,
   `package.json` and workspace files, then read one or two representative examples per area.
   For every area the feature touches (e.g. API routes and handlers, shared layers, workers,
   frontends, data access, validation, errors and logging, tests and test helpers,
   infrastructure as code, scripts and tooling), record:
   - **Structure**: folders and file names (e.g. `apps/api/v1/<module>/<route>/`).
   - **Paradigm**: how the code is written (functional or classes, handler shape, how
     dependencies are passed, async style, module format).
   - **Stack**: runtime, libraries and versions, infrastructure tools.
   - **Example**: the path, inside the boilerplate, of the file that shows it best.
3. **Use them.** The patterns are the defaults of the Technical Context, the Project Structure
   and the Phase 1 design, after `tech-context.md`. Precedence, strongest first: the
   constitution, the user input of this command, `tech-context.md`, the boilerplate. A pattern
   that conflicts with the constitution is not used: say so in research.md.
4. **Record them.** research.md gets a `## Boilerplate patterns` section: the source (path, or
   URL with ref and commit from `git -C .specify/cache/boilerplate rev-parse --short HEAD`), then
   one entry per area with structure, paradigm, stack and example path, and every deviation from
   a pattern with its reason. plan.md references that section; neither copies boilerplate code.
5. **Bootstrap from the boilerplate.** When the project has no application code yet (only
   `.specify/`, the AI agents' files (`.specify/presets/controls/rules/agents.md`), `specs/`, editor and container settings), the project starts as a
   copy of the boilerplate instead of being written from scratch. research.md gets a
   `## Boilerplate bootstrap` section: the source (as in step 4) and one row per top-level folder
   or file of the boilerplate:
   - **Keep**: copied as it is (tooling, shared layers, test helpers, local API, infrastructure
     base, scripts, frontend shell).
   - **Adapt**: copied, then changed for this project; say what (project and package names,
     table and resource names, environment values, example module renamed to this feature's).
     Always among the Adapt rows:
     - the boilerplate's product name wherever it appears (page title, logo, configuration,
       Cognito, seeds, comments), replaced by this project's;
     - the project name of every Docker Compose file (`name:`), so that boilerplate and project
       never share containers or volumes;
     - every capability the project already has and the boilerplate lacks (e.g. a variable such
       as `DYNAMODB_ENDPOINT` of an earlier plan, a dev container service): kept, with how.
   - **Drop**: not copied, with the reason (example modules this feature does not use, the
     boilerplate's own history: `CHANGELOG.md`, `TODO.md`, planning notes).
   Never copied: `.git/`, `node_modules/`, `.env*`, build and test output. The project's own
   `.specify/`, the files and folders of its AI agents (`.specify/presets/controls/rules/agents.md`), `.devcontainer/`, `.vscode/` and `.gitignore` are never
   overwritten: a difference with the boilerplate's version is listed for the user, not applied.
   The Project Structure of plan.md is the boilerplate's after this table. When the project
   already has code, skip this step: the patterns apply to the new code only.

---

{CORE_TEMPLATE}

---

## Preset checks: controls (run before the Completion Report)

1. **Constitution Check complete**: one row per constitution principle (count them), none FAIL
   without an accepted exception. Show the table in the Completion Report.
2. **Verification filled**: re-read `## Verification` in plan.md. It fails if it
   still contains a template placeholder in square brackets, `TBD`, `TODO`,
   `NEEDS CLARIFICATION`, the template example text, or the `ACTION REQUIRED`
   comment. If you cannot fill an item from spec, research and the user input,
   ask the user; do not report completion until every item is filled or `N/A`
   with a reason.
3. **Report**: include the final `## Verification` section in the Completion
   Report, so the user can review it before running the tasks command.
4. **Schemas**: every endpoint with input has its file in `contracts/schemas/inputs/`, every
   success body in `outputs/`, every error body in `errors/`; all referenced by `$ref` from the
   contract and listed in `contracts/README.md`, which also declares endpoints without input or
   without a response body; `data-model.md` has the `Schemas` section. List the schemas in the
   Completion Report.
5. **Technical context**: in the Completion Report say whether
   `.specify/memory/tech-context.md` was used, created or proposed for update, and list every
   deviation from it. It fails if the file is still missing after the plan.
6. **Boilerplate**: unless the user answered `no`, research.md has `## Boilerplate patterns`
   with the source and an entry for every area the plan touches, and, for a project without code,
   `## Boilerplate bootstrap` with every top-level item as Keep, Adapt or Drop. In the Completion
   Report give the source (and commit for a URL), the areas used, the bootstrap table and every
   deviation. The bootstrap table has the Adapt rows for the product name, the Compose project
   names and the project's own capabilities.
