# wildfly-elytron

Covers: pointers to this repo's contributing rules and verified gotchas.
Read when: before preparing a commit or PR here, or reviewing a change here.

## Source of truth for contribution rules

Where the rules actually live — read these fresh; do not rely on summaries here.

| File | Sections relevant to PR review |
|------|-------------------------------|
| `{{WILDFLY_ELYTRON_CONTRIBUTING}}` | "Pull Request Process" (title/commit format, squash policy, Jira link in description); "Code Reviews" (approval count); "Maintenance Branches" (backport target) [VERIFIED — file read] |
| `{{WILDFLY_ELYTRON_CONTRIBUTING}}` | "Legal" (DCO; sign-off not enforced by a bot — per AGENTS.md, do not flag) [VERIFIED] |
| `{{WILDFLY_ELYTRON_README}}` | Build, multi-JDK testing [VERIFIED — file exists] |
| `wildfly-checkstyle/checkstyle.xml` | Checkstyle rules (referenced from root pom) [VERIFIED — path exists] |

No bot config file (e.g. `.github/wildfly-bot.yml`) found in this repo. [VERIFIED — `.github/` not listed]

## Verified facts

| Topic | Fact |
|-------|------|
| Default branch | `2.x` (not `main`) [VERIFIED] |
| Remotes | `origin` = user's fork, `upstream` = canonical |
| Issue key | `ELY` |
| Jira host | CONTRIBUTING links `issues.redhat.com`; `wildfly-core` and `wildfly` use `redhat.atlassian.net`. Which host current ELY PRs use: [UNVERIFIED — check a recent merged PR] |
| Wrapper | none (no `mvnw`, no `.mvn/`) [VERIFIED] |
| PR template | none in the repo [VERIFIED] |
| Test modules | `tests/base`, `tests/common`, `tests/jdk21` |
| Messages file | `ELY_Messages.txt` exists at the root (purpose unverified) |
| Squash policy | CONTRIBUTING "Pull Request Process" §1: squash by default; multiple meaningful commits ok for large changes [VERIFIED — text read] |
| Approval count | CONTRIBUTING "Code Reviews": at least two WildFly Elytron committers [VERIFIED — text read] |

## Gotchas

- CONTRIBUTING §"Setting up your Developer Environment" lists JDK 11 and Maven 3.3.9. Both are stale [VERIFIED — text read]; read `jdk.min.version` in the root `pom.xml` and see [environment.md](../environment.md) for actual requirements.
- CONTRIBUTING states two committer reviews and squash by default. Fixes for a maintenance branch go to that branch first [VERIFIED — text read].
- Multi-JDK runs need a toolchain entry per JDK; Semeru is not installed here.

## Before a commit (checklist)

- [ ] Jira key in commit title; Jira link in PR description (draft, user publishes).
- [ ] [rules/review-rules.md](../rules/review-rules.md) checked.
- [ ] Checkstyle passes (runs in the normal build).
- [ ] Tests follow [guides/testing-standards.md](../guides/testing-standards.md).
- [ ] No untracked helper files in the repo.
