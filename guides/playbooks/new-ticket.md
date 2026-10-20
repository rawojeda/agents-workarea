# Playbook: new ticket

Covers: starting work on a Jira issue.
Read when: the user gives you a ticket key to implement or investigate.

## Steps

- [ ] Read `INDEX.md`: does a work item already exist? If so, continue from its `HANDOFF.md`.
- [ ] Read the Jira issue (read-only). Note the repo, affected component and acceptance criteria. If it is unclear, ask the user.
- [ ] Read `repo-notes/<repo>.md` and `rules/review-rules.md`.
- [ ] If the change touches a subsystem's management model or XML schema: read `agent-notes/INDEX.md`, then its `management-model-version-bump-guide.md`, `schema-version-bump-guide.md` and `feature-implementation-guide.md`. Run the read-only "is a bump needed" check. Draft the Zulip post and any bump-branch publishing for the user; never post or push.
- [ ] Create the work item: copy `templates/HANDOFF.md` to `work-items/<area>/<KEY>-<slug>/HANDOFF.md`; add the `INDEX.md` row (including Repo and Branch).
- [ ] Check `git status` and the current branch in `<repo>`. If there are uncommitted changes not part of this task, stop and ask. Create a task branch from the up-to-date upstream base branch: `git switch -c <KEY>-<description> upstream/<base-branch>`. (Only create a worktree if a second agent is editing the same repo in parallel; `guides/multi-agent.md`). Record repo, branch and base in the HANDOFF.
- [ ] Reproduce first: write a failing test or a minimal reproducer. Record the exact command in the HANDOFF.
- [ ] Implement the smallest change that fixes it. Follow `guides/testing-standards.md`.
- [ ] Build and test (`guides/build-and-debug.md`). If a downstream repo is affected, say so in the HANDOFF.
- [ ] At the end of the task: leave changes uncommitted (or propose commits per hard rule 2; wait for approval) and report the output of `git status` and `git diff --stat`.
- [ ] Draft the PR title and description (Jira key, Jira link) in the HANDOFF for the user to publish.
- [ ] Set status `in-review`; update the `INDEX.md` row.

Where things live in the repos: [knowledge/codebase-map.md](../../knowledge/codebase-map.md).
