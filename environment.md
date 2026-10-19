# Environment

Covers: toolchain facts verified on this machine, plus tooling behaviour that affects agents.
Read when: a build or tool fails unexpectedly, or before assuming a JDK, Maven or CLI is available.

Everything below was read from the machine or a pom. Anything else is marked "unverified". Re-check with the command in the last column; do not trust this file over the machine.

## Toolchain

| Item | Verified on this machine | How to re-check |
|------|--------------------------|-----------------|
| Default `java` | Temurin (Eclipse Adoptium) | `java -version` |
| JDKs under SDKMAN | Temurin 17, 21, 25 | `ls ~/.sdkman/candidates/java` |
| `java_home` | finds none | `/usr/libexec/java_home -V` |
| Maven | 3.9.x, from SDKMAN | `mvn -v` |
| `~/.m2/toolchains.xml` | lists Temurin 17, 21, 25. No Semeru. | `mvn toolchains:display-toolchains` |
| `~/.m2/settings.xml` | does not exist | `ls ~/.m2/settings.xml` |
| `gh` | installed | `gh --version` |
| `timeout` | not available (macOS) | `which timeout` |
| `ss` | not available. The `agent-notes` reproducer scripts use `ss -tlnp` for port checks; they fail here. | `which ss` |
| `lsof` | available; use it for port checks, e.g. `lsof -nP -iTCP:<port> -sTCP:LISTEN` | `which lsof` |
| Python | `python3` available; used by hooks and `scripts/` | `which python3` |

Consequence: the Semeru/OpenJ9 variants named in the Elytron README and `toolchains.xml.template` cannot be run here (verified: no Semeru toolchain entry).

## Per-repo build entry points (verified from the repos)

| Repo | Wrapper | Notes |
|------|---------|-------|
| `wildfly-elytron` | none: no `mvnw`, no `.mvn/` | use `mvn` |
| `wildfly-core` | `mvnw`, `.mvn/` | |
| `wildfly` | `mvnw`, `.mvn/`, `build.sh` | `build.sh` only raises the open-file limit |

Details and flags: [guides/build-and-debug.md](guides/build-and-debug.md).

## Approval and hook behaviour

| Item | Status |
|------|--------|
| Claude Code permission rules and hook facts | verified, see [guides/enforcement.md](guides/enforcement.md) |
| Bob `PreToolUse` guard on `execute_command` | verified in a fresh task, see [guides/enforcement.md](guides/enforcement.md) |
| Bob global approval list: exact-string or prefix matching | unverified. The user is running the prompt tests (`git branch`, `git status --short`, `gh pr checkout 123`, `git pull` with auto-approve off). Record results below. |
| Bob hook changes | need a new Bob task to take effect (verified) |

### Bob approval-matching test results

_Not yet reported._

## Keeping `agent-notes` fresh (the user does this; agents never fetch or pull there)

```
git -C agent-notes fetch && git -C agent-notes log --oneline HEAD..origin/main
git -C agent-notes pull --ff-only
```

Agents check a guide's age with `git -C agent-notes log -1 --format=%ad -- <file>`.

## Unverified

- Which Jira host current ELY PR descriptions link to. The Elytron CONTRIBUTING links `issues.redhat.com`; the `wildfly-core` and `wildfly` CONTRIBUTING files link `redhat.atlassian.net`. Check a recent merged PR before writing a Jira link.
- Whether a DCO/sign-off check runs at organisation level (no config found in the three repos).
