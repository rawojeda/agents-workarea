# Testing standards

Covers: what a good test looks like in these repos.
Read when: writing, reviewing or fixing a test.

## Rule

Test observable behaviour through the public API. Do not use reflection to read or set private state.

## Checklist

- [ ] Drives the code through public classes/builders, as a caller would.
- [ ] Asserts on results a caller can see (returned values, exceptions, identities found, HTTP responses).
- [ ] No `setAccessible(true)`, no `getDeclaredField/Method` on the class under test.
- [ ] External services are faked at the boundary (a mock HTTP server, an in-memory store), not by patching internals.
- [ ] Fails for the bug it targets: confirm it fails without the fix.
- [ ] One behaviour per test; the name says which.

## If a test seems to need reflection

1. Ask what behaviour the private state affects, and assert that instead.
2. If no public path reaches it, that is a design signal: raise it in the work item and ask the user before adding a package-private hook.
3. Never add production code only to make a test easier without asking.

## Example (verified to exist)

`wildfly-elytron/tests/base/src/test/java/org/wildfly/security/auth/realm/token/JwtSecurityRealmTest.java`
- Builds a `TokenSecurityRealm` with `JwtValidator.builder()` and a `MockWebServer`.
- Asserts through `assertIdentityExist` / `assertIdentityNotExist`; see `testChangedKeys`.
- Verified: no reflection in this file.

## Counter-example (verified to exist)

`wildfly-elytron/credential/store/src/test/java/org/wildfly/security/credential/store/KeystorePasswordStoreTest.java` uses `getDeclaredField("spi")` with `setAccessible(true)` (around lines 542–550). Existing code is not a licence to copy the pattern; do not extend it in new tests.

## Subsystem schema tests

Parse/marshal tests for subsystem XML (expression coverage, element ordering, stability levels): `agent-notes/feature-development/subsystem-schema-test-requirements.md`. It adds to the rules above; it does not replace them.

## Frameworks (verified: used in `tests/base`)

JUnit, JMockit, OkHttp `mockwebserver`. Follow what the module already uses; do not add a new test library without asking.
