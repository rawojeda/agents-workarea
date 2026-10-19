# wildfly-elytron

Covers: pointers to this repo's contributing rules and verified gotchas.
Read when: before preparing a commit or PR here, or reviewing a change here.

## Source of truth

- `wildfly-elytron/CONTRIBUTING.md` — sections "Contributing Guidelines" (Testing, Pull Request Process), "Code Reviews", "Maintenance Branches", "Legal". Read it fresh; do not rely on a summary.
- Also in the repo root: `README.md` (build, multi-JDK testing), `Releasing.md`, `SECURITY.md`, `CODEOWNERS`.
- Checkstyle config: `wildfly-checkstyle/checkstyle.xml` (referenced from the root pom).

## Verified facts

| Topic | Fact |
|-------|------|
| Default branch | `2.x` (not `main`) |
| Remotes | `origin` = user's fork, `upstream` = canonical |
| Issue key | `ELY` |
| Wrapper | none (no `mvnw`, no `.mvn/`) |
| PR template | none in the repo |
| Test modules | `tests/base`, `tests/common`, `tests/jdk21` |
| Messages file | `ELY_Messages.txt` exists at the root (purpose unverified) |

## Gotchas

- CONTRIBUTING mentions an old JDK and Maven version. It is stale; read `jdk.min.version` in the root `pom.xml` and see [environment.md](../environment.md).
- CONTRIBUTING links `issues.redhat.com` for Jira; the other repos use `redhat.atlassian.net`. Which host current PRs use is unverified: check a recent merged PR.
- CONTRIBUTING states two committer reviews and squash by default. Fixes for a maintenance branch go to that branch first.
- Multi-JDK runs need a toolchain entry per JDK; Semeru is not installed here.

## Before a commit (checklist)

- [ ] Jira key in commit title; Jira link in PR description (draft, user publishes).
- [ ] [rules/review-rules.md](../rules/review-rules.md) checked.
- [ ] Checkstyle passes (runs in the normal build).
- [ ] Tests follow [guides/testing-standards.md](../guides/testing-standards.md).
- [ ] No untracked helper files in the repo.
