## Base Principles (preset: base)

One line per principle; a principle scoped to a technology applies only where it is used. How to
apply them (conventions, examples) is in the project's rule files for its AI agent (for Claude Code `.claude/rules/*.md`).

### Testing

- Every feature has automated smoke, unit, integration and end-to-end tests, written before the
  code and seen failing first; each module has the types that apply to it.
- Tests live in a `spec/<type>/` folder at the top level of the module they test.
- End-to-end tests never reach the internet or a cloud account: external services are stubbed.
- Projects with a user interface: end-to-end tests drive the real interface in a real browser.
- Node.js projects: smoke, unit and integration tests use only the native test runner
  (`node:test`, `node:assert/strict`); end-to-end tests use Playwright. Any other testing
  library requires the user's approval, recorded in research.md.
- AWS projects: tests use DynamoDB Local for DynamoDB and `aws-sdk-client-mock` for the other
  AWS clients (Cognito, S3, ...); never a real AWS account.

### Code

- Files are split by responsibility and stay within about 100 lines; a split without a clean
  boundary is not required.
- Functions, variables, constants and dictionaries have names that say what they are: short is
  fine (`one`), a single letter or an abbreviation is not (`translate()`, never `t()`, even behind
  a namespace: never `view.t()`; `italianDictionary`, never `it`).
- Business logic is kept apart from the user interface and from persistence.
- Every new dependency or technology is justified in research.md.

### Data

- Values from a fixed set (statuses, roles, types) are written in UPPER_SNAKE_CASE and keep
  the same spelling in the data model, database, API, schemas and frontend code; text shown to
  users is a translated label. Exceptions: the DynamoDB shard suffix (below) and names owned by
  an external system.
- The identifier of an entity is named `id` in its own table, data model, API and schemas; a
  reference to another entity is named `<entity>Id` (`eventId`, `userId`).
- Stored data formats carry a version; a change of format bumps it and keeps older data readable
  or migrates it.
- DynamoDB: an enum attribute used as the partition key of a list index stores its shard
  suffix in the same attribute (`ACTIVE#0`), never in a separate attribute.

### APIs

- REST endpoint paths use the singular entity name in every segment (`/v1/user/{id}`).
- Updates use PATCH with only the changed fields; PUT only for a specific need, with the whole
  entity.

### Security by design

- No secrets in code: use a secret manager or environment variables.
- Validate the input of every endpoint.
- Least privilege for access and for data: every user, role and function gets only the
  permissions it uses, and every API, view, log and store exposes or keeps only the data its
  consumer needs, so that an attack or a data breach reaches as little sensitive data as possible.
- No personal data in logs; every external flow uses TLS and declares its authentication.

### Proposals

- Whenever there is something for the user to approve (a spec, plan, contracts or tasks change, files
  of `infrastructure/` or `scripts/`, configuration, rules), the chat answer stays as usual and
  `proposal/README.md` at the project root describes it: what was asked, what has already changed (files), what is proposed and still waits for approval, the points of attention
  (risks, open decisions, what was not verified). A new proposal replaces the file; update it as
  the proposal changes and mark what the user approves.
