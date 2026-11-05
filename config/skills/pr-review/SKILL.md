---
name: pr-review
description: Review a PR (someone else's, your own, or a local branch before push) using the standard playbook.
argument-hint: "<repo> <pr-number> | local <repo> [quick]"
---

Read `agents-workarea/guides/playbooks/pr-review.md` and follow it exactly.

Arguments: $ARGUMENTS (`<repo> <pr-number>` for a PR; `local <repo>` for the current branch before push; add `quick` for a lighter pass).
Ask only for what is missing, and at most one question.
