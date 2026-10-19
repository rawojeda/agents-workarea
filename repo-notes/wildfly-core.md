# wildfly-core

Covers: pointers to this repo's contributing rules and verified gotchas.
Read when: before preparing a commit or PR here, or reviewing a change here.

## Source of truth

- `wildfly-core/CONTRIBUTING.md` — a short file that points to the project's online contributing docs. Read it, then follow its links.
- Related: `wildfly/docs/src/main/asciidoc/_hacking/pullrequest_standards.adoc` and `contributing.adoc` are the WildFly-wide standards. Whether they apply to WildFly Core in every detail is unverified; ask if unsure.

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
