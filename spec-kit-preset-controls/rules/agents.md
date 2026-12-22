# AI agent files (preset: controls)

The commands of this preset never assume an AI agent: they take the project's agent from
`"integration"` in `.specify/integration.json` (written by `specify init --ai <agent>`) and use the
files of its row below. When the file is missing or the agent is not listed, use the last row.

| Agent (`integration`) | Instruction file | Rule files | Agent files and folders |
| --- | --- | --- | --- |
| `claude` | `CLAUDE.md` or `.claude/CLAUDE.md` | `.claude/rules/*.md` | `CLAUDE.md`, `.claude/` |
| `copilot` | `.github/copilot-instructions.md`, else `AGENTS.md` | `.github/instructions/*.instructions.md` | `.github/copilot-instructions.md`, `.github/instructions/`, `.github/prompts/`, `.github/agents/` |
| `cursor-agent` | `AGENTS.md` | `.cursor/rules/*` | `AGENTS.md`, `.cursor/` |
| `gemini` | `GEMINI.md` | `.agents/rules/*.md` | `GEMINI.md`, `.gemini/`, `.agents/` |
| `codex` | `AGENTS.md` | `.agents/rules/*.md` | `AGENTS.md`, `.codex/`, `.agents/` |
| any other | `AGENTS.md` | `.agents/rules/*.md` | `AGENTS.md`, `.agents/` |

- **Instruction file**: what the project is, commands, folders, workflow. Read the first one that
  exists.
- **Rule files**: how to apply the constitution in this project, one file per topic. The deploy
  rules are the `deploy.md` file or the `deploy/` folder there (for Claude Code
  `.claude/rules/deploy.md` or `.claude/rules/deploy/`).
- **Agent files and folders**: never overwritten when copying a boilerplate. With several agents
  installed (`installed_integrations`), protect the files of every one of them.
- `.github/` holds CI workflows too: only the Copilot paths above count as agent files.
