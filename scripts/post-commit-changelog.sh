#!/usr/bin/env sh
# post-commit hook (.githooks/post-commit): regenerates CHANGELOG.md with
# git-cliff and adds it to the commit just made, so every commit carries its own entry.
set -e

# The amend below runs post-commit again: the variable stops the second run.
if [ -n "$CHANGELOG_AMEND" ]; then
  exit 0
fi

# A rebase, merge, cherry-pick or revert replays commits: amending them would change the history being replayed.
for state in rebase-merge rebase-apply MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD; do
  if [ -e "$(git rev-parse --git-path "$state")" ]; then
    exit 0
  fi
done

pnpm run --silent changelog

# The pathspec commits only CHANGELOG.md: other staged changes stay out of the amend.
if [ -n "$(git status --porcelain -- CHANGELOG.md)" ]; then
  git add CHANGELOG.md
  CHANGELOG_AMEND=1 git commit --amend --no-edit --quiet -- CHANGELOG.md
fi
