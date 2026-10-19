# Build and debug

Covers: how to build, test and debug each repo, limited to what was verified in the poms and on this machine.
Read when: building, running tests, attaching a debugger, or a build fails.

Read versions from the pom at use time (`grep` the property). Toolchain facts: [environment.md](../environment.md). Known failures: [lessons/known-errors.md](../lessons/known-errors.md).

## Run in the base clone on a task branch (or worktree for parallel agents)

See [multi-agent.md](multi-agent.md). Two agents installing the same SNAPSHOT clash in `~/.m2`.

## Build order

`wildfly-elytron` -> `wildfly-core` -> `wildfly`. A downstream repo only sees upstream changes after the upstream repo is installed, and only if its version property points at that SNAPSHOT.

| Property | Defined in |
|----------|-----------|
| `version.org.wildfly.security.elytron` | `wildfly-core/pom.xml` |
| `version.org.wildfly.core` | `wildfly/pom.xml` |

Check the current value and whether it is a SNAPSHOT before relying on a local install.

## Per repo

| | `wildfly-elytron` | `wildfly-core` | `wildfly` |
|---|---|---|---|
| Launcher | `mvn` | `./mvnw` | `./mvnw` (or `./build.sh`, which only raises the open-file limit) |
| `-Dquickly` | no | yes | yes (sets `skipTests`, `skipITs`, `maven.javadoc.skip`, `checkstyle.skip`, `enforcer.skip`, `license.skip`) |
| `-Djpda` profile | no | yes | yes |
| `-DallTests` | n/a | in `testsuite/pom.xml` | in the `testsuite/aggregator-*` and `testsuite/preview` poms |
| Checkstyle | configured in root pom (`wildfly-checkstyle/checkstyle.xml`) | unverified | `mvn checkstyle:checkstyle` per its contributing doc |

Elytron specifics (verified in `pom.xml`):
- Surefire runs with `reuseForks=false`.
- `jdk.min.version` and `jdk.test.version` are pom properties; the compile `<release>` is lower than `jdk.min.version`. Read them, do not copy them.
- Multi-JDK test runs: `-Djdk.test.version=<n>` (and `-Djdk.test.vendor`) via the `single-version-test` profile. Needs a matching toolchain entry.
- Test modules: `tests/base`, `tests/common`, `tests/jdk21`.

## Run one test

| Repo | Command shape | Status |
|------|---------------|--------|
| `wildfly-elytron` | `mvn test -pl <module> -Dtest=<Class>` | verified on this machine from a worktree: `mvn test -pl util -Dtest=ArrayIteratorTest -o` gave BUILD SUCCESS, 7 tests run, 0 failures, with checkstyle running in the same build. Run with `-o` (offline), so dependencies were already in `~/.m2`; a first online run is unverified. `target/` stays git-ignored. |
| `wildfly-core`, `wildfly` | `./mvnw test -pl <module> -Dtest=<Class>` | unverified on this machine |

## Debug

- `wildfly-core` and `wildfly`: `-Djpda` adds a JDWP agent to surefire. The poms set `suspend=y` and a fixed port (read it from the `surefire.jpda.args` property). Surefire then waits for a debugger.
- `wildfly-elytron`: no `jpda` profile. Unverified alternative: `-Dmaven.surefire.debug`.
- Debugging a running server, building WildFly from source, or overriding component versions: `agent-notes/reproducer-development/wildfly-development-workflow.md`. Its ports and versions are examples; use your own port (see [multi-agent.md](multi-agent.md)) and read versions from the poms.
- **Port collision:** the port is global. Before using it, check it is free (`lsof -i :<port>`), and record it in the work item's HANDOFF.

## Gotchas

- `timeout` does not exist on macOS; do not use it in commands.
- Do not run `mvn install` concurrently from multiple tasks or working trees at once.
- Do not leave build output, logs or notes untracked inside the upstream repos (hard rule 4).
