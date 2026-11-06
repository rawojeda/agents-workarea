# wildfly

Covers: pointers to this repo's contributing rules and verified gotchas.
Read when: before preparing a commit or PR here, or reviewing a change here.

## Source of truth for contribution rules

Where the rules actually live — read these fresh; do not rely on summaries here.

| File | Sections relevant to PR review |
|------|-------------------------------|
| `wildfly/CONTRIBUTING.md` | Top-level pointers only; defers entirely to the three adoc files below [VERIFIED — file read] |
| `wildfly/docs/src/main/asciidoc/_hacking/contributing.adoc` | Environment setup, Jira workflow, commit & push (`git commit -m 'WFLY-XXXX …'`), rebase, quality (checkstyle) [VERIFIED — file read] |
| `wildfly/docs/src/main/asciidoc/_hacking/pullrequest_standards.adoc` | PR title must include Jira key; description must link the issue; commit messages must reference Jira; squash/commit policy; response to review comments; scope of changes [VERIFIED — file read] |
| `wildfly/docs/src/main/asciidoc/_hacking/github_setup.adoc` | Git/GitHub setup; not PR-process rules [VERIFIED — file exists] |
| `wildfly/.github/wildfly-bot.yml` | Bot checks: description must match `https://redhat.atlassian.net/browse/WFLY-\d+`; `skip` pattern `(?i)no\s+(?:jira\|issue)\s+(?:required\|needed)`. Notifies area owners by directory. Read it fresh — it changes as reviewers are added/removed [VERIFIED — file read] |
| `wildfly/testsuite/README.md` | Testsuite docs [VERIFIED — file exists; contents not read] |

## Verified facts

| Topic | Fact |
|-------|------|
| Default branch | `main` |
| Remotes | `origin` = user's fork, `upstream` = canonical |
| Issue key | `WFLY` |
| Wrapper | `mvnw`, `.mvn/`, `build.sh` (raises open-file limit only) |
| Core version | property `version.org.wildfly.core` in the root pom |
| Flags | `-Dquickly` and `-Djpda` in the root pom; `-DallTests` in the `testsuite/aggregator-*` and `testsuite/preview` poms |
| Checkstyle | `mvn checkstyle:checkstyle` is the documented pre-check |

## Gotchas

- A full build is large. Use `-Dquickly` for a compile-only check, and say so in the HANDOFF; it skips tests, checkstyle, enforcer and license checks.
- Testing a core or Elytron change here needs those SNAPSHOTs installed and the version properties pointing at them. See [guides/build-and-debug.md](../guides/build-and-debug.md).
- `check_logging.sh` exists at the root (purpose unverified; read before running).

## Before a commit (checklist)

- [ ] Jira key in commit title; Jira link in PR description (draft, user publishes).
- [ ] [rules/review-rules.md](../rules/review-rules.md) checked.
- [ ] Checkstyle passes.
- [ ] Tests follow [guides/testing-standards.md](../guides/testing-standards.md).
- [ ] No untracked helper files in the repo.
