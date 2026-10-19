# Playbook: new ticket

Covers: starting work on a Jira issue.
Read when: the user gives you a ticket key to implement or investigate.

## Steps

- [ ] Read `INDEX.md`: does a work item already exist? If so, continue from its `HANDOFF.md`.
- [ ] Read the Jira issue (read-only). Note the repo, affected component and acceptance criteria. If it is unclear, ask the user.
- [ ] Read `repo-notes/<repo>.md` and `rules/review-rules.md`.
- [ ] Create the work item: copy `templates/HANDOFF.md` to `work-items/<area>/<KEY>-<slug>/HANDOFF.md`; add the `INDEX.md` row.
- [ ] Create a worktree from the up-to-date upstream base branch (`guides/multi-agent.md`). Record branch, path and base in the HANDOFF.
- [ ] Reproduce first: write a failing test or a minimal reproducer. Record the exact command in the HANDOFF.
- [ ] Implement the smallest change that fixes it. Follow `guides/testing-standards.md`.
- [ ] Build and test (`guides/build-and-debug.md`). If a downstream repo is affected, say so in the HANDOFF.
- [ ] Before any commit: show files, title and description; wait for approval (hard rule 2).
- [ ] Draft the PR title and description (Jira key, Jira link) in the HANDOFF for the user to publish.
- [ ] Set status `in-review`; update the `INDEX.md` row.
