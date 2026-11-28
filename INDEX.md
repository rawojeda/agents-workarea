# agents-workarea — Index

Private workspace for agent notes and work tracking. Not part of any upstream repo.

## Work items

The table of work items is local-only (git-ignored): `work-items/INDEX.md`. Read it at the start of a session.
If the file does not exist, no work items have been started yet: create it from the header below when you add the first row.

```
| Area | Item | Repo | Branch / worktree | Status | Owner | Handoff |
|------|------|------|-------------------|--------|-------|---------|
```

One row per item. Path is `work-items/<area>/<item>/HANDOFF.md`. Update the row when status changes.
Single writer per repo: the active owner for a given `Repo` has exclusive write access; other agents may read, review or investigate but not edit that repo.
Status values: `planned`, `active`, `blocked`, `in-review`, `done` (then move to `archive/`).

## Rules and lessons (read before acting)

| File | Read when |
|------|-----------|
| [rules/review-rules.md](rules/review-rules.md) | Before reviewing or preparing any commit or PR |
| [rules/comments-style.md](rules/comments-style.md) | Before drafting any PR, Slack or Zulip reply |
| [lessons/known-errors.md](lessons/known-errors.md) | Investigating a build, test or tooling failure |
| [lessons/lessons-inbox.md](lessons/lessons-inbox.md) | Proposing a new rule (propose only) |

## Guides

| File | Read when |
|------|-----------|
| [guides/enforcement.md](guides/enforcement.md) | Changing permissions or hooks; asking why a command was blocked |
| [config/README.md](config/README.md) | Which `public/` files are symlinks or snapshots; recreate or roll back; `check-links.sh` |
| [guides/multi-agent.md](guides/multi-agent.md) | Starting, handing off or parallelizing work |
| [guides/testing-standards.md](guides/testing-standards.md) | Writing or reviewing tests |
| [guides/build-and-debug.md](guides/build-and-debug.md) | Building, running tests, debugging |
| [guides/playbooks/pr-review.md](guides/playbooks/pr-review.md) | Reviewing a PR |
| [guides/playbooks/compare-reviews.md](guides/playbooks/compare-reviews.md) | Consolidating independent PR or local branch reviews |
| [guides/playbooks/pr-triage.md](guides/playbooks/pr-triage.md) | Triaging all open PRs of a repo |
| [guides/playbooks/new-ticket.md](guides/playbooks/new-ticket.md) | Starting a new ticket |
| [guides/playbooks/feature-study.md](guides/playbooks/feature-study.md) | Studying how a feature works |

## Reference

| Path | Content |
|------|---------|
| [environment.md](environment.md) | Verified local toolchain facts |
| `repo-notes/<repo>.md` | Per-repo pointers to CONTRIBUTING and verified gotchas |
| `knowledge/<area>/` | Durable learnings that outlive a work item |
| `templates/` | HANDOFF and other templates |
| `archive/` | Closed work items, paths preserved |
