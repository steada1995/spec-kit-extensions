/*
 * Commit messages in Conventional Commits, checked by the commit-msg hook:
 * type(scope): description, the scope being the preset or extension touched, or repo (README.md).
 */
export default {
  extends: ['@commitlint/config-conventional'],
  rules: {
    'type-enum': [2, 'always', ['feat', 'fix', 'refactor', 'perf', 'docs', 'test', 'build', 'ci', 'chore']],
    'scope-enum': [2, 'always', ['base', 'checks', 'controls', 'deps', 'repo']],
    'scope-empty': [2, 'never'],
    'subject-case': [2, 'always', 'lower-case'],
    'body-max-line-length': [2, 'always', 120]
  }
};
