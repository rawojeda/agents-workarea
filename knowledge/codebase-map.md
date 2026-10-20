# Codebase map

Covers: where things live in the three repos (Elytron subsystem, schemas, modules, tests). Rows were checked by reading the file or listing the path; the Status column says which.
Read when: starting a feature study, a ticket or a PR review and you need to find the right directory.

Freshness: check the SHAs below against `git -C <repo> rev-parse --short HEAD`. If the repo moved on, re-verify the rows you rely on. Dependency chain: `wildfly-elytron` -> `wildfly-core` -> `wildfly`.

| Repo | Branch | Short SHA | Working tree |
|------|--------|-----------|--------------|
| `wildfly-elytron` | `2.x` | `8ed8a15ba2` | clean |
| `wildfly-core` | `main` | `8df5ae9486` | clean |
| `wildfly` | `main` | `36bbaa98eb` | clean |
| `agent-notes` | `main` | `8951b79` | clean |

Status: `read` = file opened or grepped for the named symbol; `listed` = path exists, contents not read.

| What | Where | Status |
|------|-------|--------|
| Elytron subsystem code (package `org.wildfly.extension.elytron`) | `wildfly-core/elytron/src/main/java/org/wildfly/extension/elytron/`; Maven artifact `wildfly-elytron-integration` (`wildfly-core/elytron/pom.xml`) | read |
| Subsystem name `elytron`, schema registration, model registration | `wildfly-core/elytron/src/main/java/org/wildfly/extension/elytron/ElytronExtension.java#ElytronExtension.initializeParsers` and `#ElytronExtension.initialize` (calls `registerSubsystemModel(new ElytronDefinition(...))`) | read |
| Schema enum and root resource | `wildfly-core/elytron/.../ElytronSubsystemSchema.java#ElytronSubsystemSchema` (enum), `.../ElytronDefinition.java#ElytronDefinition` | read (declarations only) |
| Extension registration (ServiceLoader) | `wildfly-core/elytron/src/main/resources/META-INF/services/org.jboss.as.controller.Extension` (names `ElytronExtension`) | read |
| XSD schemas | `wildfly-core/elytron/src/main/resources/schema/wildfly-elytron_<n>_<m>.xsd`, plus `wildfly-elytron_community_*` files | read (header of one file) |
| Attribute descriptions | `wildfly-core/elytron/src/main/resources/org/wildfly/extension/elytron/LocalDescriptions.properties` | read (head) |
| Log messages | `wildfly-core/elytron/.../_private/ElytronSubsystemMessages.java` (interface `ElytronSubsystemMessages`) | read (declaration) |
| Subsystem parse and transformer tests | `wildfly-core/elytron/src/test/java/org/wildfly/extension/elytron/` (e.g. `SubsystemParsingTestCase`, `SubsystemTransformerTestCase`) | listed |
| Subsystem XML fixtures | `wildfly-core/elytron/src/test/resources/org/wildfly/extension/elytron/*.xml` (e.g. `audit-logging.xml`) | read (head of one file) |
| JBoss Module for the extension | `wildfly-core/core-feature-pack/common/src/main/resources/modules/system/layers/base/org/wildfly/extension/elytron/main/module.xml` (resource `wildfly-elytron-integration`) | read (resources section) |
| JBoss Modules for the Elytron libraries | `wildfly-core/core-feature-pack/common/src/main/resources/modules/system/layers/base/org/wildfly/security/elytron*/main/module.xml` (e.g. `elytron-base` lists `wildfly-elytron-*` artifacts) | read (`elytron-base` only) |
| Galleon feature groups (default config) | `wildfly-core/core-feature-pack/galleon-common/src/main/resources/feature_groups/*elytron*.xml` (`elytron-common.xml` configures `subsystem.elytron.*` features) | read (head of `elytron-common.xml`) |
| Elytron version used by core | property `version.org.wildfly.security.elytron` in `wildfly-core/pom.xml` | read |
| Core version used by WildFly | property `version.org.wildfly.core` in `wildfly/pom.xml` | read |
| Core integration tests | `wildfly-core/testsuite/elytron` (tests under `src/test/java/org/wildfly/test/{integration,security}`) | listed |
| WildFly integration tests for Elytron | `wildfly/testsuite/integration/elytron` (`src/test/java/org/wildfly/test/integration/elytron/<topic>`) | listed |
| WildFly security subsystems | `wildfly/ee-security` (`org/wildfly/extension/eesecurity`), `wildfly/elytron-oidc-client` (`org/wildfly/extension/oidc`) | listed |
| WildFly security modules | `wildfly/ee-feature-pack/galleon-shared/src/main/resources/modules/system/layers/base/org/wildfly/security/`, `wildfly/galleon-pack/galleon-shared/.../org/wildfly/security/` | listed |
| Elytron library modules | `wildfly-elytron/<module>` (root `pom.xml` has a `<module>` list; e.g. `credential`, `sasl`) | listed (pom module list only partly read) |
| Elytron library tests | `wildfly-elytron/tests/{base,common,jdk21}` | listed |
| Management model, schema and feature guides | `agent-notes/feature-development/*.md` (index: `agent-notes/INDEX.md`) | listed |
| WildFly-side wiring for a specific feature | depends on the feature | not mapped; find per study |
