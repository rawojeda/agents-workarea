# Playbook: feature check
Covers: evaluating ONE feature against the documented WildFly feature process, with evidence and human questions, not a compliance verdict.
Read when: asked to check one proposal, analysis PR or tracking issue; never run merely to validate this playbook or its skill.

## Inputs and authority

Input: `<proposal path | PR number | issue number> [promotion]`. Proposal paths are repository-relative; numbers refer to `wildfly/wildfly-proposals` unless the user specifies otherwise. Establish whether a number is a PR or issue; do not guess. `promotion` includes prior-feature artifacts.
Read workspace `AGENTS.md`, then the primary sources in the Source map below at run time.
The sources win over this playbook. If a source disagrees with a criterion below, report the source wording and mark the criterion ⚠. Do not copy source text into this playbook; refer to criterion IDs and `path#heading`.
Use the supplied arguments, then collect each input from its primary source (see Evidence bundle). Ask only for missing information that prevents target resolution, at most one question; otherwise report unavailable inputs and continue conditionally. Do not decide applicability or invent exemptions.

## Source map (read at run time, read-only)

`{{KEY}}` is a path registered in `agents-workarea/config/paths.env`; `agents-workarea/config/paths.local.env` (if it exists) overrides it. Read both files, resolve each key you need, then read the resolved path (relative values are relative to the workspace root). If a key is not registered, the file is missing or unreadable, mark its criteria ❓ and name the key and path; never guess a path or substitute memory.
| Alias | Key(s) | Use for |
|---|---|---|
| F | `{{WILDFLY_PROPOSALS_FEATURE_PROCESS}}` | Stages, feature team, requirements matrix, promotion |
| T | `{{WILDFLY_PROPOSALS_DESIGN_DOC_TEMPLATE}}` | Front matter and analysis sections |
| R / G | `{{WILDFLY_PROPOSALS_README}}` / `{{WILDFLY_PROPOSALS_CONTRIBUTING}}` | Applicability FAQ, proposal linking; PR/commit rules |
| I | `{{WILDFLY_PROPOSALS_ISSUE_TEMPLATE}}` | Tracker issue form |
| K | `{{WILDFLY_PROPOSALS_CHECKER_SCRIPT}}` and `{{WILDFLY_PROPOSALS_CHECKER_WORKFLOW}}` | What the existing checker already enforces. Read only; never run |
| S | `{{WILDFLY_STABILITY_LEVELS_DOC}}` | Meaning of the stability levels in the server |
| A1 / A3 / A4 | `{{AGENT_NOTES_FEATURE_IMPLEMENTATION_GUIDE}}` / `{{AGENT_NOTES_SCHEMA_VERSION_BUMP_GUIDE}}` / `{{AGENT_NOTES_SCHEMA_TEST_REQUIREMENTS}}` | Model/schema bump and schema-test practice (engineering guides, not process policy) |
| Repo | `{{WILDFLY_REPO}}`, `{{WILDFLY_CORE_REPO}}`, `{{WILDFLY_ELYTRON_REPO}}` (`CONTRIBUTING.md`, code, tests, docs) | Implementation, tests and docs evidence |
Freshness: record `git -C {{WILDFLY_PROPOSALS_REPO}} rev-parse --short HEAD`, its branch, and `git -C <repo> log -1 --format=%ad -- <file>` for each source file you rely on (agent-notes: check age with `{{AGENT_NOTES_REPO}}` before relying on a guide). If the working tree of `{{WILDFLY_PROPOSALS_REPO}}` differs from `upstream/main` for a source file (`git diff --stat upstream/main -- <file>`), read `git show upstream/main:<file>` and say so. No fetch: the clones may lag upstream, so state in the report that they may be behind and leave any `git fetch` to the user.

## Model map

If a named model is unavailable, record the actual model used; do not pretend a switch occurred. Bob uses its single model for all phases.
| Phase | Claude Code | Codex/GPT | Bob |
|---|---|---|---|
| 0 Data collection | haiku | GPT-6-Luna | single model |
| 1 Applicability report | sonnet | GPT-6.1-Sol | single model |
| 2 Level A | haiku | GPT-6-Luna | single model |
| 3 Level B | sonnet | GPT-6.1-Sol | single model |
| 4 Level C | sonnet | GPT-6.1-Sol | single model |
| 5 Report | sonnet | GPT-6.1-Sol | single model |

## Boundaries and independent runs

- Repositories are read-only: no git writes (including fetch/checkout), downloads, clones, builds or tests. Write only this run's evidence/report under `agents-workarea/feature-checks/`;
- Never create/edit/comment/review/merge/label/assign/close remote objects or post questions. GitHub, Jira, Zulip and Slack drafts remain local.
- Until your own `CHECK.md` is written, do not read earlier runs, your own or another agent's; do not list their contents. A path-existence check solely to avoid a collision is allowed. Use primary inputs, not prior evaluations.
- If subagents are used, remind each of the hard rules by name.

## Criteria

Levels: **A** a specified field, link or path exists (existence is not adequacy or approval). **B** compare content with the documented requirement; keep uncertainty and inferred associations apart from literal matches. **C** human authority, actual participation/approval, applicability or live configuration: an agent can quote records, never certify them. Criteria are proposed, not adopted policy. Read each cited heading before judging; "Check" is a pointer, not a substitute.

### Upstream
| ID | Lvl | Criterion | Source `path#heading`; where to look |
|---|---|---|---|
| UP-01 | C | Applicability: does this change fall within the process? Do not assume a bug-fix, small-change or library-only exemption. | F intro; R "Do I have to use the process?" (K1) |
| UP-02 | A | Analysis path and PR exist for applicable work. Experimental has two readings (K2); do not pick one. | F "Kickoff" vs "The Requirements" (Requirement Analysis row) |
| UP-03 | A | Analysis PR description links its GitHub issue; PR title and commit message identify that issue. | G "Contributing Guidelines"; PR body/title, commit subject |
| UP-04 | A | Analysis records related issues and affected Git repositories. | T "Related Issues", "Affected Projects or Components"; F "Kickoff" |
| UP-05 | A | Public wildfly-dev invitation for feature-team volunteers (needs a supplied message URL/text). | F "Kickoff" |
| UP-06 | C | Tracker self-assigned, in the planning project, with Status, stability and WildFly Release fields reflecting the stage; an uncertain release may stay unset. | F "Kickoff", "Planning", "In Progress", "Ready for Merge", "Done"; I (live board needed) |
| UP-07 | B | Feature team names a developer and SME; preview+ also an Outside Perspective. Read assignments in context, not just non-empty fields. | F "The Feature Team"; T front matter `feature-team` |
| UP-08 | C | Role eligibility and real participation meet the role definitions; default includes QE and technical-writing expertise in SME/Outside Perspective roles. | F "Subject Matter Experts", "Outside Perspective", "The Requirements" (Feature Team row) |
| UP-09 | B | Analysis content explains the feature: overview, user stories, requirements, backwards compatibility, security. Substance, not headings or template placeholders. | T sections; F "The Requirements" (Requirement Analysis row) |
| UP-10 | B | Testing evidence matches the stability level (test plan text, named tests, changed test paths, results). Formal approval belongs to UP-11. | F "The Requirements" (Test Plan, Test Development rows); T "Test Plan" |
| UP-11 | C | Required reviews/verification and team readiness confirmed by responsible people: analysis approval (preview+), default QE plan approval/verification, team readiness before Ready for Merge; Done after all work merges. Outside Perspective manual verification at community+ is a "should". | F "The Requirements", "Outside Perspective", "Ready for Merge", "Done" |
| UP-12 | B | Documentation matches the analysis and stability level; Core work may use a follow-up WildFly docs PR. | F "The Requirements" (Documentation row); T "Community Documentation" |
| UP-13 | B | Related-issue and affected-project descriptions match the work across repos. Separate exact key/link matches from inferred associations. No universal PR-list field exists; completeness needs the owner. | T "Related Issues", "Affected Projects or Components"; F "Done"; commits/PR bodies in each repo |
| UP-14 | A | A promotion starts a new tracker issue and a new analysis; the same document is not reused. Relationship syntax is K's job. | F "Kickoff" NOTE, "Feature Promotion"; T front matter `promotes`/`promoted-by` |
| UP-15 | B | Preview/community promotions list new requirements plus changed/removed inherited ones; default promotions list all requirements. | T "Requirements", "Changed requirements" |
| UP-16 | B | A preview analysis has substantive `Future Work` about promotion (discussion with area leaders is a human fact). | F "Special Requirements for `preview` Stability" |
| UP-17 | B | Implementation, admin-client compatibility, domain transformation and component validation meet the stability matrix; keep "encouraged" vs "required". Experimental Final-library wording is unresolved (K3). | F "The Requirements" (Implementation, Domain Transformation, Admin Clients, Component Validation rows); S; code in Repo |
| UP-18 | C | Model/schema version-bump order: the two guides differ (K4). Do not infer a preferred order. | A1 "Version Bump Workflow"; A3 "Relationship to Management Model Versions" |
| UP-19 | C | Authority/scope of released-schema immutability and of the blocked Minimal Configuration Coverage (K5). | A3 "Frozen Schemas After .Final Release"; A4 "1d. Minimal Configuration Coverage" |

### Known ambiguities (verify each against its source in this run; cite its `path#heading`)
| Ref | Blocks | What conflicts |
|---|---|---|
| K1 | UP-01 | F/R state scope and "yes" for new user-controllable behavior but define no exemptions (bug fixes, small internal changes, extensions). Note G "Miscellaneous Changes" is a separate path for the proposals repo itself. Who decides: process maintainers/component lead. |
| K2 | UP-02 | F "Kickoff" requires an analysis PR for all work; the F matrix gives experimental an issue description only. Who: process maintainers. |
| K3 | UP-17 | F matrix, Implementation row, experimental: "Third party libraries in Final version??". Who: process maintainers. |
| K4 | UP-18 | A1 says model bump first, schema bumps branch from it; A3 says both on one branch, schema commit first. Who: subsystem maintainers/guide authors. |
| K5 | UP-19 | A3 declares released schemas frozen (authority/scope not stated); A4 "1d" is marked BLOCKED and cites a note file; check whether that note exists under `{{AGENT_NOTES_REPO}}`. Who: subsystem maintainers/guide authors. |
If a source no longer shows a conflict, drop the K item and say so. Add new conflicts you find as K-items in your report.

## Statuses

| Status | Meaning |
|---|---|
| ✅ observed | The criterion's scoped evidence is present and supports the stated observation; never substitutes for human approval. |
| ⚠ needs judgement | Available evidence permits competing interpretations or needs further content assessment; explain the uncertainty. |
| ❌ not observed | A required artifact was not found in successfully read sources; state exactly where it was searched. This is not a non-compliance verdict. |
| ❓ not checkable | Necessary data is unavailable or the criterion depends on people/live configuration; name the responsible role. |
| ⛔ blocked | A K-item blocks this part of the criterion; cite it and give both readings. Name who can resolve it. |

Give each included criterion one primary status: explicit blocker first; otherwise C or unavailable evidence is not checkable; distinguish unresolved judgment from observed/not observed evidence. Include level and conditional scope in the note. Counts are descriptive, never a score.
Missing, empty, failed or unreadable input data is unavailable, not proof of a missing artifact. An empty project/board array means **board data unavailable**. An APPROVED review is an observed event, not proof of whole-team readiness or role eligibility. A missing code-to-analysis backlink and the order in which PRs were opened or merged are observed practice, never criteria and never a failure. "Possibly outdated" may be said only with dated evidence for the specific source (cite its `git log` date and the newer contradicting source); otherwise report ⚠ with both readings.
Responsible roles (name roles, not people): Developer, SME, Outside Perspective, QE, technical writer, release coordinator/WildFly mergers (F), component lead, process maintainers, subsystem maintainers (guides), board/repository administrators (live configuration).

## Evidence bundle (Step 0)

Each input has a primary source. Try it first; record a gap only after the attempt fails (see Step 0). A saved copy or export is a fallback, never a substitute for a live read when the live read works.
| Input | Fields / links / paths | Primary source | Fallback / needs a person |
|---|---|---|---|
| Applicability and target | deliverable, user-visible change, stability, initial/promotion/follow-up | supplied description and the proposal | owner decides K1; never inferred from a missing proposal |
| Proposal text | repo-relative `.adoc`, revision; prior paths for promotion | analysis PR head via `gh api` (open PR) or `{{WILDFLY_PROPOSALS_REPO}}` (merged); say which one and its revision | the other one; missing version |
| Tracking issue | URL/number, object type, creation date, assignee | `gh api repos/<owner>/<repo>/issues/<n>` | assignment history needs a person |
| Analysis PR | repo/number, body/title, dates, reviews, head revision | `gh api repos/<owner>/<repo>/pulls/<n>` (+ `/reviews`, `/files`) | approval scope stays C |
| Jira issues | upstream keys in proposal/commits and their relation to components | keys cited in the proposal, commits and PR bodies; Jira content only from a supplied export | contents, type, versions, status |
| PRs per repo | Elytron/Core/WildFly/others; code vs tests vs docs; explicit links vs inferred | `gh api` on each repo; local branches only if present | complete inventory, superseded work; owner confirms |
| Testing | stability-level plan, test classes/suites, results | plan text in the proposal; changed test paths from the PR files | external suites/CI, QE/manual verification |
| Documentation and clients | analysis promises, docs/quickstart paths, API descriptions, HAL/CLI impact | PR files and the analysis text | missing docs/client records |
| Team and board | named roles, attributed decisions, Status/stability/release fields | issue/PR comments and assignments via `gh api`; project fields only if the API returns them | eligibility, live board, readiness decisions (C) |

## Report wording

| Situation | Report |
|---|---|
| Source read | `[VERIFIED]` path, revision/date and heading/field; literal match separate from inference |
| Scoped evidence absent | `[NOT FOUND]` with searched files/fields; not a claim it never happened |
| Human authority or live configuration | ❓ with responsible role and missing confirmation; quote any observed event separately |
| Empty `projectItems` | board data unavailable |
| APPROVED review | event/user/state only; readiness and eligibility not checkable |
| Missing earlier PR metadata | earliest PR/order not checkable; dates only for identified records |
| Contradictory sources | K-item with both readings |

## Steps

### 0 — Resolve target and collect the evidence bundle
Resolve the proposal/tracker/analysis relationship from the supplied arguments first, then read each input from its primary source in the Evidence bundle table. Record missing or inferred associations explicitly.
Derive a safe `<proposal-slug>` from the repo-relative path (remove `.adoc`, replace separators with hyphens); if unresolved, use `pr-<number>` or `issue-<number>`. Reject traversal/absolute components. Use the actual agent name and local timestamp with timezone recorded in the report.
Reserve `agents-workarea/feature-checks/<proposal-slug>/<agent>/<YYYY-MM-DD_HHMM>/`. `feature-checks/` is local-only and may not exist: create the parent folders first (`mkdir -p` up to the `<agent>/` level), then the run folder with exclusive final-directory creation (plain `mkdir`, which fails if it exists). On collision, wait for a fresh minute timestamp; never reuse, replace or overwrite a prior run. Keep primary evidence in this new folder; do not add an INDEX work-item row.
Network reads: before collecting, run `gh auth status` once and record the result. For PR, issue and repository data use only `gh api <REST-path>` with default GET, subject to the session's network permissions. No `-X`, `--method`, `-f`, `-F`, `--field`, `--raw-field` or `--input`; no GraphQL/mutation endpoints or other network clients. Do not execute the GitHub-writing proposal checker (K).
A gap is recorded only after the call was attempted, and the record says which case it was: not authenticated, denied by the session, not found (404), private/forbidden (403) or network error. If `gh` is unauthenticated or the network is down, put that at the top of `CHECK.md` and mark the run **partial**; never fall back silently to a stale local copy. Record the retrieval time of every GitHub object read, because open PRs and issues change.
Select only needed JSON fields with `--jq`; `--paginate --jq` filters each page and can yield JSON Lines. Do not combine `--slurp` with `--jq`. Save object responses as `.json`, record streams as `.jsonl`, and preserve failure versus valid-empty distinctions. Use `jq` to inspect narrow fields; keep tool output short. Jira/non-GitHub sources need a supplied export or are recorded unavailable; no private identifiers or personal data in saved notes.
Read the Source map files now (F, T, R, G, I, K, S; A1/A3/A4 only if the work touches model/schema) and note revisions.

### 1 — Applicability gate (report only)
Report UP-01's supplied scope evidence, uncertainty and blocking questions; **never decide** whether the process applies. Continue other checks conditionally on the stated scope. List any criterion IDs excluded for a documented scope reason; uncertainty is not an exemption.

### 2 — Level A
For each relevant A row, inspect the listed fields/links/paths. Cite the exact searched source for not-observed artifacts; unavailable input is not checkable. Read K to see what the checker already enforces (categories, issue field, stability value, relationship paths and reciprocity at time of writing): report those as covered by K rather than duplicating or running it. Do not change a criterion's level because it needs network evidence.

### 3 — Level B
For each relevant B row, compare content with the cited source. Give file/revision and field/heading/path/URL for each observation, separating literal matches from inference. Report uncertainty as needs judgement; do not manufacture a criterion from a case pattern or certify a human decision.

### 4 — Level C
List each relevant C criterion as not checkable, or blocked where a K-item applies; either way explain the agent's limit and name the responsible role. Quote any approval/state event only as a fact. Prepare questions locally; never post them.

### 5 — Write CHECK.md
Create the new run's `CHECK.md` once, using exclusive file creation. Keep these sections in this order:
1. **Target and evidence inputs used:** invocation/scope, agent/model, timestamp/timezone, `gh auth status` result and whether the run is **partial**, proposal/PR/issue identity, repository/source revisions and retrieval times of each GitHub object; the Source map files read with SHA/date and whether the clones may lag upstream; conditional assumptions and excluded criterion IDs with reasons.
2. **Counts per status:** all five statuses, including zeros; one primary status per included criterion; no score or overall compliant/non-compliant verdict.
3. **Criterion table:** `criterion ID | status | evidence file/field/URL | note`; cite the source for every observation and search boundary, with [VERIFIED], [REPORTED] or [INFERRED] as appropriate.
4. **A person must confirm:** responsible role, criterion/K-item IDs, both readings for unresolved contradictions and unposted draft questions.
5. **What could not be read:** network, Jira, board and other unavailable sources, attempts/access limits and their impact; distinguish board data unavailable from absence.
Recheck counts and citations before writing; report the output path and limits. Prior runs may be consulted only after this independent report exists, and only if separately relevant to the user's request. Do not overwrite it with later comparisons.

## TL;DR
- Self-contained: criteria live here, evidence comes from the Source map files read at run time; never read `knowledge/`.
- Resolve one target, then read each input from its primary source: GitHub objects via permitted public GETs, process docs from the clones. Record a gap only after a failed attempt; say the run is partial if the network was unavailable.
- Sources win over this playbook; applicability is report-only.
- Separate observed, needs judgement, not observed, not checkable and blocked; no verdict or score.
- Reserve a new run folder; do not read earlier runs until your own CHECK.md is written.
- Keep C decisions explicit; name people by role and never post draft questions.
