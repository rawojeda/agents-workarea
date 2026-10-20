# Review rules

Rules learned. Check every rule before reviewing or preparing any commit or PR.
Add a rule only after the user accepts it (see `lessons/lessons-inbox.md`).

## Enforcement Overview

- **Enforced by the build**:
  - No rules are strictly and consistently checked for all files by the build. Checkstyle runs but does not enforce the specific custom import order or consistently reject alternative license headers.
- **Judgement calls / Manual review**:
  - R-001 (License/copyright header on new files): Requires manual/judgment check as different header variants (SPDX vs JBoss/Red Hat Apache 2.0) apply depending on the repository.
  - R-002 (Import order): Requires manual review as imports are not strictly validated by checkstyle.
  - R-003 (Tests): Judgment call during test design and manual review. Refer to the comprehensive checklist in the testing guide.

## Entry format

### R-NNN — short title
- **Rule**:
- **Applies to**: repo / area
- **Source**: PR link and comment
- **Check**: how to verify the rule before committing

---

### R-001 — License/copyright header on new files
- **Rule**: Every newly created file must include the appropriate copyright/license header corresponding to its repository and file type.
- **Applies to**: `wildfly-elytron`, `wildfly-core`, `wildfly`
- **Source**: Reviewer feedback on PR, reported by the user
- **Check**: Manual review [VERIFIED].
  - For `wildfly-core` and `wildfly`: Use the SPDX header for Java:
    ```java
    /*
     * Copyright The WildFly Authors
     * SPDX-License-Identifier: Apache-2.0
     */
    ```
    And for XML/XSD:
    ```xml
    <!--
      ~ Copyright The WildFly Authors
      ~ SPDX-License-Identifier: Apache-2.0
      -->
    ```
    (Note the tilde `~` prefixed to each line within the XML/XSD comment).
  - For `wildfly-elytron`: Both the JBoss/Red Hat Apache 2.0 header and the SPDX header are accepted. For the JBoss/Red Hat header, the copyright year is chosen as the current year of creation (or original creation year for moved files). Older files do not need to be updated.
  - Verification: Checkstyle may run but does not consistently block alternative/missing headers across all repos, and no license-maven-plugin enforces this for Java.

### R-002 — Import order
- **Rule**: Java imports must be ordered in groups separated by blank lines: static imports first, then standard java/javax packages, then other packages.
- **Applies to**: `wildfly-elytron`, `wildfly-core`, `wildfly`
- **Source**: Reviewer feedback on PR, reported by the user
- **Check**: Manual review [VERIFIED].
  - Intended order (with blank lines):
    ```java
    import static ...

    import java.* and javax.*

    all other imports
    ```
  - Verification: Not strictly enforced by the build or checkstyle; multiple committed files across all three repos violate this order (e.g. no blank lines, mixed static imports, etc.).
  - Ambiguity: Location of `jakarta.*` is unspecified by the user's rule; java and javax grouping is also not fully clarified (some files separate them with a blank line, some do not).

### R-003 — Tests
- **Rule**: Avoid tests that depend on private internals of the class; prefer tests that reproduce runtime behavior through the public API.
- **Applies to**: `wildfly-elytron`, `wildfly-core`, `wildfly`
- **Source**: Reviewer feedback on PR, reported by the user
- **Check**: Manual review [VERIFIED].
  - Guidelines and details are thoroughly described in [guides/testing-standards.md](../guides/testing-standards.md), which already covers all aspects of this feedback.
