# wildfly-core

Covers: pointers to this repo's contributing rules and verified gotchas.
Read when: before preparing a commit or PR here, or reviewing a change here.

## Source of truth for contribution rules

Where the rules actually live — read these fresh; do not rely on summaries here.

| File | Sections relevant to PR review |
|------|-------------------------------|
| `wildfly-core/CONTRIBUTING.md` | A short file. Contains: Jira key in PR title and commits (§ "Issues" and PR template). Points to `https://docs.wildfly.org/27/Hacking_On_WildFly.html` for the full contribution guide [VERIFIED — file read]. **The URL contains a hardcoded version (27); the current version may differ — treat as potentially outdated.** |
| `wildfly-core/.github/PULL_REQUEST_TEMPLATE.md` | Jira link in description required; Jira key in title and commits [VERIFIED — file read] |
| `wildfly/docs/src/main/asciidoc/_hacking/pullrequest_standards.adoc` | PR title format, commit message format, squash/commit policy, response to review comments [VERIFIED — file read]. wildfly-core's own CONTRIBUTING defers to the WildFly-wide guide; whether every WildFly rule applies to wildfly-core in full is [UNVERIFIED — ask if unsure] |
| `wildfly/docs/src/main/asciidoc/_hacking/contributing.adoc` | Jira usage, commit and push, rebase instructions [VERIFIED — file read] |

No `.github/wildfly-bot.yml` in wildfly-core. [VERIFIED — `.github/` listed, no bot yml] Approval count and squash enforcement: not stated in wildfly-core's own files; defer to WildFly-wide docs [UNVERIFIED for wildfly-core specifically].

## Verified facts

| Topic | Fact |
|-------|------|
| Default branch | `main` |
| Remotes | `origin` = user's fork, `upstream` = canonical |
| Issue key | `WFCORE` |
| Wrapper | `mvnw`, `.mvn/` |
| Contains | the `elytron` subsystem (`wildfly-core/elytron/`) |
| Elytron version | property `version.org.wildfly.security.elytron` in the root pom |
| Flags | `-Dquickly`, `-Djpda` in the root pom; `-DallTests` in `testsuite/pom.xml` |
| Logging check | `check_logging.sh` at the repo root (purpose unverified; read before running) |

## Gotchas

- Testing an Elytron change here needs the Elytron SNAPSHOT installed and the version property pointing at it. See [guides/build-and-debug.md](../guides/build-and-debug.md).
- Changing the management model usually touches schema and subsystem tests; see `agent-notes/INDEX.md` for the team's feature guides.

## Before a commit (checklist)

- [ ] Jira key in commit title; Jira link in PR description (draft, user publishes).
- [ ] [rules/review-rules.md](../rules/review-rules.md) checked.
- [ ] Tests follow [guides/testing-standards.md](../guides/testing-standards.md).
- [ ] No untracked helper files in the repo.
