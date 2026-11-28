# Playbook: feature study

Covers: studying how an existing feature works, from zero, without changing code. Output is a set of files under `knowledge/<area>/<feature>/`, one per phase.
Read when: asked "how does X work" across one or more repos. Audience: a Java developer new to security. Explain each term on first use; short sentences; tables.

## TL;DR

- Studies one feature in 8 phases (0 setup, 1 concept, 2 operations, 3 configuration, 4 code trace, 5 tests, 6 walkthrough, 7 verify); each phase writes its own file.
- Default pause: stop after phase 1 and ask the user if the concept matches; `full` skips the pause, `stepwise` stops after every phase.
- Evidence: every code claim cites `repo/path#symbol` with a tag (`[VERIFIED]`, `[REPORTED]`, `[INFERRED]`); read-only; never commit, push or post.
- Output: `knowledge/<area>/<feature>/` (`README.md`, `01-concept.md` ... `06-walkthrough.md`). `knowledge/` is local-only; create the folder (`mkdir -p`) if it does not exist.
- Every file starts with its own TL;DR, written last (see Phase files).

Arguments: feature, optional starting point, optional `full` (no pause after phase 1) or `stepwise` (stop after every phase). Default: stop after phase 1.

## Evidence rules

- Every claim about code cites `repo/path#symbol`. A line number is allowed only together with the short SHA of that repo, recorded in `README.md`.
- Read a path or symbol before citing it. Never invent classes, paths, ticket numbers or PR numbers. Mark anything unverified.
- Tags: `[VERIFIED]` read in code or ran it, `[REPORTED]` someone said it, `[INFERRED]` deduced.
- Theory comes from sources, not memory: fetch specs and official docs, cite the URL, paraphrase. Cite an RFC or spec number only if you fetched it. Anything else is `[INFERRED]`.
- No version numbers, ports or "last updated" dates. Freshness is the SHAs in `README.md`. Public information only; no private or embargoed details.
- Read-only: do not edit repo files, create files inside the repos or run builds. Only read-only `git` and `gh` (GET only). Subagents may do wide searches; re-verify every path and symbol they report before citing it.
- Update mode: if the folder exists, read its `README.md` first, extend and correct, never regenerate.
- Never commit, push or write to GitHub, Jira, Zulip or Slack (AGENTS.md hard rules). Open questions are drafts for the user.

## Phase files

- Each phase file (01 to 06) stays under ~150 lines, TL;DR included. If it does not fit, link to code paths instead of pasting code.
- Each phase file starts with a `## TL;DR` block of at most 8 lines (bullets or a small table), written LAST, after the body is finished and verified. It may only contain claims the body proves: same evidence tag, same `repo/path#symbol`, no new claims, classes or facts.

| File | TL;DR holds |
|------|-------------|
| `01-concept.md` | what it is, the problem it solves, the mental model in 5 lines |
| `02-operations.md` | one line per operation: entry point -> exit point |
| `03-configuration.md` | what is configured and where, with the most important attribute |
| `04-code-trace.md` | the main path in one line, with the 3 or 4 key classes |
| `05-tests.md` | which tests cover which operation, and the biggest gaps |
| `06-walkthrough.md` | the scenario in 5 steps |
| `README.md` | study-level TL;DR (max 8 lines): the feature in one sentence, phases done, main open questions, then the 5 self-check questions |

## Phases (each writes its own file; tick it in `README.md`)

- [ ] **0 Setup** -> `README.md`. Ask at most ONE question, only if feature or area is unclear.
  - Quick search: which of `wildfly-elytron`, `wildfly-core`, `wildfly` really contain the feature. The others are read only for build wiring (poms, JBoss Modules).
  - Record per repo: branch, short SHA, dirty or clean. If a repo is on a task branch with unrelated changes, warn and ask which ref to study.
  - Look for existing knowledge: `knowledge/`, a previous study folder (update it), and `agent-notes` guides on the topic (`{{AGENT_NOTES_INDEX}}`; Jakarta EE Security / Soteria -> `{{AGENT_NOTES_JAKARTA_EE_SECURITY_PATTERNS}}`). Reuse, but re-verify.
  - Create a work item (`templates/HANDOFF.md`) only if the study spans several sessions.
- [ ] **1 Concept** -> `01-concept.md`. What it is, the problem it solves, how it works conceptually, mental model in 5 lines, glossary, prerequisites, previous approach or alternatives.
  - WHY IT WAS CREATED: find the introducing commits (`git log --diff-filter=A`, `git log -S<symbol> --reverse`), read their messages and linked PRs (`gh`, GET only). Cite Jira keys only if seen in a commit or PR.
  - **STOP by default**: ask the user whether this matches their understanding. Continue without stopping only with `full`. With `stepwise`, stop after every phase.
- [ ] **2 Operations** -> `02-operations.md`. Table: operation | what it does | ENTRY POINT (first class or method a consumer calls or the framework invokes, and how it is reached: API call, SPI / ServiceLoader registration, configuration) | EXIT POINT (what it returns, produces or changes) | where it is tested.
- [ ] **3 Configuration** -> `03-configuration.md`. How it is turned on: WildFly subsystem (schema, parser, resource definitions, attributes, capabilities, services), a CLI example, a `standalone.xml` example, and non-WildFly configuration (programmatic API, client config files, system properties) where they exist. For each attribute, the code that reads it. Use real examples from tests or test resources, never invented ones. Optional: agent-notes schema, management-model and feature-implementation guides, after `git log -1 --format=%ad -- <file>` to check their age.
- [ ] **4 Code trace** -> `04-code-trace.md`. Per operation, hop by hop: `repo/path#Class.method` | what happens | evidence tag. Include cross-repo wiring: which pom or `module.xml` makes the code available where.
- [ ] **5 Tests** -> `05-tests.md`. Per operation: tests that verify observable behaviour, fixtures, how to run one (commands from [build-and-debug.md](../build-and-debug.md); mark `unverified` if not run), coverage gaps, and tests that depend on internals (factual note; see [testing-standards.md](../testing-standards.md)). Do not run tests by default: a run writes `target/` and may touch `~/.m2`. Propose the command and wait for approval.
- [ ] **6 Walkthrough** -> `06-walkthrough.md`. One realistic scenario from configuration to result through WildFly. Primary form: numbered table (step | actor | `repo/path#Class.method` | what happens | evidence). Also a Mermaid sequence diagram (IntelliJ renders it only with its Mermaid support enabled; the table is primary). Static by default: follow the code in `wildfly-core` and `wildfly`, and name the `wildfly` integration tests that exercise the feature, if any. Runtime verification (start a server, enable logs) is OPT-IN: propose exact commands, run nothing without approval, mark the walkthrough `[INFERRED]` where not run.
- [ ] **7 Verify** -> `README.md`. For every cited `path#symbol`, confirm the file exists and the symbol is found (read-only grep; do not save a script). Check that every TL;DR claim is traceable to its body; remove or correct any that is not. List everything unverified; open questions as a draft for the user to ask the team; 5 short self-check questions the documents answer.

`README.md` holds: repo / branch / short SHA / dirty table, the phase checklist, unverified list, open questions, self-check questions.

## Where to look

Codebase locations: [knowledge/codebase-map.md](../../knowledge/codebase-map.md). Check the SHAs; if the repo moved on, re-verify the rows you rely on.
