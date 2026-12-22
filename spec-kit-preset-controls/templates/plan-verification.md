## Verification

<!--
  ACTION REQUIRED: Describe how the RESULT will be verified (not the quality of
  the requirements: that is what checklists are for). Tests and Quality gates
  become the Definition of Done of tasks.md; Release checks that need work become
  tasks; Developer approval is asked at the end of implement. Remove a line only if it truly does not apply, and say why.
-->

- **Tests**: [scope of each test type required by the constitution, per user story,
  e.g. "US1: unit for NotificationService, integration with SMTP stub, e2e status
  change → email"]
- **Quality gates**: [lint, build]
<!--
  Disabled for now: code review and security review (the AI agent's review commands)
  are not quality gates; do not list them.
-->
- **Release checks**: [migrations rehearsed, feature flags, rollback plan, monitoring.
  Deploys and actions on shared environments only as allowed by the project's
  deploy rules (`deploy.md` or `deploy/` among the rule files of its AI agent, `.specify/presets/controls/rules/agents.md`)]
- **Developer approval**: [what the developer reviews before accepting the feature]
