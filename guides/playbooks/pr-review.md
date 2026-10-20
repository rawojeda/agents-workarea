# Playbook: PR review

Covers: reviewing someone's PR, or the user's own commits before push.
Read when: asked to review a PR or a local branch.

Output is a draft for the user. Never post it (hard rule 1).

## Steps

- [ ] Read `rules/review-rules.md` and `repo-notes/<repo>.md` (then that repo's CONTRIBUTING).
- [ ] Get the code read-only: `gh pr view <n>`, `gh pr diff <n>`, `gh pr checks <n>`. To run it, check it out on a task branch (or make a worktree if the base clone is already in use; see `guides/multi-agent.md`); verify `git status` first.
- [ ] Read the linked Jira issue; confirm the PR does what it asks, and nothing else.
- [ ] Check the repo's conventions: Jira key in title and commit messages, Jira link in description, commit scope, checkstyle.
- [ ] Check tests against `guides/testing-standards.md`; confirm they fail without the fix.
- [ ] PR touches a management model or XML schema: apply the "PR Review Guidelines" in `agent-notes/feature-development/management-model-version-bump-guide.md` and `schema-version-bump-guide.md`, and the "Review Checklist for AI Agents" in `subsystem-schema-test-requirements.md`.
- [ ] Check the change in the dependency chain: does it need a matching change in `wildfly-core` or `wildfly`?
- [ ] Build or run tests if the claim depends on it; tag findings `[VERIFIED]`, `[INFERRED]`.
- [ ] Draft comments in the user's style (`rules/comments-style.md`).

## Output

| Section | Content |
|---------|---------|
| Blocking | must change, with file and line |
| Non-blocking | suggestions |
| Questions | for the author |
| Verified / not verified | what was run, what was only read |

New review rules learned go to `lessons/lessons-inbox.md`.

Where things live in the repos: [knowledge/codebase-map.md](../../knowledge/codebase-map.md).
