# Spec Kit extensions

Presets and extension for Spec Kit `>=1.4.0,<1.5.0`.

Requirements: `python3` >= 3.9 on PATH, for the `checks` scripts, with PyYAML, for the composition
of `append`/`wrap` templates.

| Folder | Type | Id | Version | What it does |
|---|---|---|---|---|
| `spec-kit-checks/` | extension | `checks` | 0.6.0 | Checks run by code after `specify`, `clarify`, `tasks`, `implement` and `converge` (stable IDs, tasks rules). Needs `python3` >= 3.9. |
| `spec-kit-preset-base/` | preset | `base` | 0.8.0 | The organization's principles, appended to the constitution (testing, code, data, APIs, security, proposals). |
| `spec-kit-preset-controls/` | preset | `controls` | 0.15.0 | Agile tasks.md, Verification section, Constitution Check per principle, reference boilerplate, rules for plan, tasks, implement, converge and constitution, files of the project's AI agent read from `.specify/integration.json`. Requires `checks` `>=0.6.0,<0.7.0`. |

## Install

First install the Spec Kit CLI (`specify`), in a version from 1.4.0 up to, but not including, 1.5.0.
It needs [uv](https://docs.astral.sh/uv/) and Python 3.11+:

```bash
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git@v1.4.0
specify version
```

If the project does not use Spec Kit yet, initialize it from its root (example for Claude; `--force`
merges into a non-empty folder without asking):

```bash
specify init --here --force --integration claude --script sh
```

Then, from the project root, in this order (`controls` requires `checks`); `<path>` is where this
repository is cloned:

```bash
specify extension add --dev <path>/spec-kit-checks
specify preset add --dev <path>/spec-kit-preset-controls
specify preset add --dev <path>/spec-kit-preset-base
```

After a new version of a preset, update it with its id (column Id above):

```bash
specify preset update base --dev <path>/spec-kit-preset-base
specify preset update controls --dev <path>/spec-kit-preset-controls
```

Then run `/speckit-constitution` again when `base` changed.

## Tests

```bash
cd spec-kit-checks && python3 -m unittest discover -s tests
```

## Commits and changelog

Only for who commits to this repository; installing the presets does not need it. Requires Node.js
24 and pnpm, once per clone:

```bash
pnpm install   # commitlint, git-cliff and the hooks of .githooks/
```

- `pre-commit`: runs the tests above; if one fails, the commit stops.
- `commit-msg`: `commitlint` on the message (`commitlint.config.mjs`): `type(scope): description`,
  description in lower case, no final period (e.g. `feat(controls): ask which boilerplate to use`).
  - Types: `feat`, `fix`, `refactor`, `perf`, `docs`, `test`, `build`, `ci`, `chore`.
  - Scopes: `base`, `checks`, `controls`, `deps`, `repo` (the whole repository). A new preset or
    extension adds its scope to `commitlint.config.mjs` and to this list.
- `post-commit`: regenerates `CHANGELOG.md` from the commits (`pnpm run changelog`, `cliff.toml`)
  and adds it to the commit just made. Never edit it by hand; `test`, `ci` and `chore` are left out.

In an emergency, `SKIP_GIT_HOOKS=1 git commit ...` skips the hooks for one commit.

Each folder has its own README with the full rules.
