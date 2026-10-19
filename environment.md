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
| Bob `PreToolUse` guard on `execute_command` | verified in a fresh task, and from `public/agent-notes` (Bob IDE only, not Bob CLI), see [guides/enforcement.md](guides/enforcement.md) |
| Bob rules load via the symlinked `AGENTS.md` | verified in Bob IDE launched from `public/` (see below) |
| Bob global approval list: matching semantics | observed, one data point: exact command string, not prefix (see below). Not documented. |
| Bob `SessionStart` hook output reaches Bob | **unverified** (not visible in the IDE) |
| Bob hook changes | need a new Bob task to take effect (verified) |

### Bob test results (user-reported, Bob IDE, auto-approve off)

**A. Rules load via the symlinked `AGENTS.md`: passed.** Bob quoted all 9 hard rules and reported an empty work-item
table. Not verified: whether the `SessionStart` hook output reaches Bob (not visible in the IDE, and reading `INDEX.md`
is also explained by `AGENTS.md` itself). Bob's symlink handling for `.bob/settings.json` and `.bob/hooks/` is still
untested because those files are not linked.

**B. Guard hook from `public/agent-notes`: verified.** `git push --dry-run` and `gh pr create --help` were blocked with a
`guard:` reason; `git status` ran. Bob IDE only, not Bob CLI. Which hook fired (workspace or user-level) is not known.

**C. Approval list, Bob IDE launched from `public/` (not a git repo): verified by the user watching the UI.** An approval
prompt appeared for each of `git branch`, `git status --short`, `gh pr checkout 123` and `git pull`; the user accepted
each (they then failed with "not a git repository", which is irrelevant).
- Removing bare `git` and `gh` from `~/.bob/settings/settings.json` worked: `gh pr checkout` and `git pull` now prompt.
  The current list has no bare `git` or `gh` entry (read from the file).
- Matching is **not** by prefix: `git status --short` prompted although the list has `git status`. Entries appear to
  approve only the exact command string. Observed, one data point; not documented.
- The workspace file `.bob/settings.json` also lists `execute_command(git status *)`, which would match
  `git status --short`, and it still prompted. So `permissions.allow` in that file seems to have no effect in Bob IDE
  (inferred from the same data point, not tested separately).
- Untested: plain `git status` without flags (expected to run silently).
- Residual risk: choosing "always approve" in a prompt adds that exact command to the list. Do not do it for
  `git pull`, `git checkout` or any `gh` command, and review `approvedCommands` now and then.
- Bob's own report ("no prompt appeared") was wrong because it cannot see its UI. Only the user's observation counts.

## Keeping `agent-notes` fresh (the user does this; agents never fetch or pull there)

```
git -C agent-notes fetch && git -C agent-notes log --oneline HEAD..origin/main
git -C agent-notes pull --ff-only
```

Agents check a guide's age with `git -C agent-notes log -1 --format=%ad -- <file>`.

## Unverified

- Which Jira host current ELY PR descriptions link to. The Elytron CONTRIBUTING links `issues.redhat.com`; the `wildfly-core` and `wildfly` CONTRIBUTING files link `redhat.atlassian.net`. Check a recent merged PR before writing a Jira link.
- Whether a DCO/sign-off check runs at organisation level (no config found in the three repos).
