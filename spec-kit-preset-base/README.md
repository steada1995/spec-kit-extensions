# Base Principles preset

Spec Kit preset (`base`) with the organization's principles: testing, code, data, APIs, security
and proposals. It appends `templates/constitution-base.md` to the constitution template, so
`/speckit-constitution` writes them in every project's constitution and the Constitution Check of
`/speckit-plan` verifies them. Works with Spec Kit `>=1.4.0,<1.5.0`.

Requirements: `python3` >= 3.9 with PyYAML on PATH (the composition of `append` templates uses it).

## Where each rule goes

To decide where a rule goes, ask: *if it is broken, must the plan be stopped?* If yes, it is a
principle and goes in the constitution; if not, it goes in the project's rules or instructions.

| Kind of rule | Where |
| --- | --- |
| Architectural constraints, non-negotiable principles | this preset, `templates/constitution-base.md`: one line each |
| Structure and rules of tasks | `controls` preset (`rules/tasks-rules.md`) |
| How to write code: names, components, test style, examples | the rule files of the project's AI agent (e.g. `.claude/rules/*.md` for Claude Code), referring to the constitution |
| How to work in the repo: commands, folders, workflow | the instruction file of the project's AI agent (e.g. `CLAUDE.md` for Claude Code, `AGENTS.md` for others) |

A rule lives in one place only. A principle tied to a technology says so at the start of the line
("Node.js projects: ..."). Every project's instruction file contains the line:

```markdown
For specifications, plans and tasks follow the Spec Kit workflow; the principles are in `.specify/memory/constitution.md`.
```

To apply the principles also in projects without Spec Kit, import the same file in the AI agent's
user-level instructions. With Claude Code: in `~/.claude/CLAUDE.md`,
`@<path>/spec-kit-preset-base/templates/constitution-base.md`.

## Adding a principle

Add one line under the right `###` heading of `templates/constitution-base.md`. Bump `version` in
`preset.yml`, then in each project run
`specify preset update base --dev <path>/spec-kit-preset-base` and `/speckit-constitution` again.

## Install

```bash
specify preset add --dev ./spec-kit-preset-base
specify preset resolve constitution-template
```

The constitution is never rewritten on install: in a project that already has one, run
`/speckit-constitution` again.
