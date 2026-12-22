---
description: Create or update the project constitution from interactive or provided principle inputs, one line per principle, using the instruction file of the project's AI agent as context.
handoffs:
  - label: Build Specification
    agent: speckit.specify
    prompt: Implement the feature specification based on the updated constitution. I want to build...
---

## Preset rules: controls (read before the core instructions)

These rules come from the `controls` preset. Where they conflict with the core
instructions below, these rules win.

### K1. Project context

Before writing the constitution, read the project's instruction file, the one of
its AI agent in `.specify/presets/controls/rules/agents.md`, if it exists, to understand what the project is: purpose, domain, stack,
constraints. Use it to fill the project name and to keep the principles
consistent with the project.

- Do not copy its operational content (commands, folders, workflow) into the
  constitution.
- If the user input and that file disagree on what the project is, ask the
  user.

### K2. One principle, one line

The constitution states each principle in one line: the constraint a plan is
checked against, not how to apply it. Details, examples and code conventions
stay in the project's rule files (those of its AI agent, `.specify/presets/controls/rules/agents.md`), which refer
back to the constitution. A principle scoped to a technology says so at the
start of the line ("Node.js projects: ...").

- Keep the sections added by presets (for example Base Principles) as they are
  in the template: do not reword, merge or repeat them in the project's own
  principles.

---

{CORE_TEMPLATE}
