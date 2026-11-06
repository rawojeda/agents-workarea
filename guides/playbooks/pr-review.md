# Playbook: PR review

Covers: reviewing someone else's PR, your own PR, or a local branch before commit or push.
Read when: asked to review a PR or a local branch.

## Modes

| Mode | Invocation | What |
|------|------------|------|
| PR review | `<repo> <pr-number>` | Someone else's PR or your own |
| Local review | `local <repo>` | Current branch vs upstream base; also check commit messages and Jira key (see repo's CONTRIBUTING via `repo-notes/<repo>.md`) |
| Quick | add `quick` to either | Phases 2–4 in one pass; skip depth checks |

---

## Model map

A user changes models by editing this table only.

| Phase                     | Claude Code | Codex/GPT | Bob |
|---------------------------|-------------|-----------|-----|
| 1 Context                 | sonnet | GPT-6.1-Sol | single model, run all phases in order |
| 2a PR process compliance  | haiku | GPT-6-Luna | ↑ |
| 2b File format            | haiku | GPT-6-Luna | ↑ |
| 3 Common errors and tests | sonnet | GPT-6.1-Sol | ↑ |
| 4 Performance/memory      | sonnet (conditional — see phase 4) | GPT-6.1-Sol | ↑ |
| 5 Security                | opus | GPT-6-Astra | ↑ |
| 6 Summary                 | sonnet | GPT-6.1-Sol | ↑ |


---

## Output layout

Each agent writes to its own subfolder: `work-items/<area>/PR<number>/<agent>/`
(e.g. `claude/`, `codex/` or `bob/`). For local mode, use the task's existing work item folder with the same `<agent>/` subfolder.

| File | Content                                                                    |
|------|----------------------------------------------------------------------------|
| `context.md` | Diff, PR metadata, head SHA(the PR head; in local mode, HEAD of the reviewed branch), Jira summary (written once by the main agent) |
| `findings.md` | One section per phase, accumulated by subagents                            |
| `REVIEW.md` | Final verdict + findings table + suggested PR comments                     |

One writer per file. Do not read another agent's folder until your own `REVIEW.md` is written — independent reviews are the point.

Update `INDEX.md` only if a new work item is created for this review (per AGENTS.md).

### Compare mode (optional)

Run it only after at least two agent folders contain a finished `REVIEW.md`, in a new session. Given the folders, produce `PR<number>/COMPARE.md`. Draft only; never posted.

- **TL;DR first** (≤ 3 lines): where the two agree, what only one saw, and whether the verdicts match.
- **Agreed**: findings both raised.
- **Only one**: findings only one agent raised. Re-open each one at the head SHA and mark it `[VERIFIED]` or `[UNCONFIRMED]`; never copy it over unchecked.
- **Disagreements**: same finding with different severity, or different verdicts.

Invoke by pointing to the two folders explicitly.

---

## Orchestration rules

- **The main agent only orchestrates.** It saves `context.md`, spawns subagents, and writes `REVIEW.md`.
- **Static by default.** Use `gh pr view`, `gh pr diff`, `gh pr checks` (GET only). Fetch the PR ref with `git fetch`; read files at the head without checking out: `git show <ref>:path/to/file`. Never switch branches in a base clone.
- **Each subagent:** reads only the files and diff hunks it needs; writes its section to `findings.md`; returns ≤ 5 lines.
- **Remind every subagent of AGENTS.md hard rules** (read-only, no git writes, no posting...), because it is not guaranteed that subagents inherit those rules.
- **Running tests is opt-in.** Ask the user once per review, not per command. Then run `mvn test -pl <module>` only (add `-am` if sibling modules are needed).
    - Own PR or local mode with the branch already checked out in the base clone: run in place.
    - Someone else's PR: use a worktree at the PR head (`git worktree add`), so the user's working tree stays untouched.
    - Two agents running tests on the same repo: each uses its own worktree.
- `mvn clean` is fine in the agent's own worktree or in a tree where the agent is the only writer; never in a tree another agent or the user is using.
- Never `mvn install` by default: it writes the SNAPSHOT to the global `~/.m2`, which overwrites other agents' builds and silently changes what the user's own builds consume. If another repo must consume the change, ask the user first and use a separate `-Dmaven.repo.local`.
- Never start a server without explicit approval (check the port is free and record it). See `guides/multi-agent.md` for SNAPSHOT and port rules.
- Never post anything to GitHub, Jira, Zulip or Slack.

---

## Phases

### Phase 1 — Context
Input: PR/branch description, linked ticket, previous review comments, changed files.
Read the ticket read-only through a Jira connector if one is available. If not, use the PR text and ask the user to paste the ticket. Never write to Jira.
Confirm the PR does what the ticket asks, and nothing else (flag unrelated changes).
Check whether previous review comments were addressed.
Output: a short "what the PR does and what it claims"; open concerns from prior rounds.

### Phase 2a — PR process compliance (PR mode only; skip in local mode)

Build the checklist fresh from the repo's real contribution docs listed in `repo-notes/<repo>.md`. Do not copy rules into this playbook; cite the source section for each item.

Gather the mechanical data with one read-only call:
```
gh pr view <n> --json title,body,baseRefName,commits,statusCheckRollup,labels,reviews
```

Check at minimum:
- Title format and presence of the Jira key (source: each repo's CONTRIBUTING/PR-template/bot config).
- Description links the issue and describes the change.
- Base branch matches the repo's expected base (check `repo-notes/<repo>.md`); for a backport, the target is the relevant maintenance branch.
- Commit messages reference the Jira key and count fits the repo's squash/commit policy.
- Automatic check status (CI green / pending / failing).
- Number of approvals vs. what the docs require — report as information only, not a fault of the author.
- Do NOT flag sign-off (`git commit -s`); it is not enforced in these repos (AGENTS.md).

**Calibrate before flagging**: compare with 3–5 recently merged PRs in the same repo (`gh pr list --state merged --repo <owner/repo>`, read-only). If practice consistently differs from the doc, report "documentation may be outdated", not a violation.

Each item has one of three states: ✅ met · ❌ not met · ❓ cannot be verified (state why: org-level check, CI not visible, etc.).

Only ❌ items also become findings.

### Phase 2b — File format
Read `rules/review-rules.md` and `repo-notes/<repo>.md` and apply them.
Do NOT restate the rules in findings; reference them by rule ID.
Check: license header (new files), import order, naming conventions, checkstyle.

### Phase 3 — Common errors and tests
Apply `rules/code-pitfalls.md` to the diff.
Before flagging a potential error, read the full file at the PR head for context (`git show <ref>:path`).
Tests: apply the rules in `rules/review-rules.md` that concern tests or code behaviour, and `guides/testing-standards.md`: are the tests necessary, and do they verify observable behaviour? "Confirm they fail without the fix" only if the user approved running tests (see Orchestration).
If the diff touches a subsystem's management model or XML schema: apply the "PR Review Guidelines" in `agent-notes/feature-development/management-model-version-bump-guide.md` and `schema-version-bump-guide.md`, and the "Review Checklist for AI Agents" in `subsystem-schema-test-requirements.md`

### Phase 4 — Performance and memory (conditional)
Run only if the diff touches threads, caches, loops, I/O, network or collections.
Understand how the feature is used (one-shot vs per-request, stateless vs stateful, threading model) before judging.

### Phase 5 — Security
Scale depth by zone: full analysis for authentication, TLS, JWT, JWKS, credentials and parsing untrusted input; brief otherwise.
Check: sensitive data in logs, input validation, token handling, DoS (unbounded loops, retries, caches, resource leaks).

### Phase 6 — Summary
Re-open each finding at the PR head SHA to confirm it still exists.
Drop findings that are no longer present; downgrade those that are mitigated.
Write `REVIEW.md` (format below).

---

## Findings rules

Report a finding only with:
- Location: `repo/path#symbol` or `file:line` at the head SHA (record that SHA).
- Tag: `[VERIFIED]` (read directly in code) or `[INFERRED]`.
- Severity: 🔴 blocks merge · 🟠 important · 🟡 minor · 🔵 suggestion/question.
- Effort: S / M / L.

Cap each phase at ~10 findings, highest severity first.
Never restate code that the diff already shows.

---

## REVIEW.md format

1. **Verdict line** with counts: `Needs revision · 🔴 1 · 🟠 2 · 🟡 3 · 🔵 2` (verdicts: Ready to merge / Needs minor changes / Needs revision / Needs discussion)
2. **TL;DR** (≤ 8 lines, written last, only claims the findings table proves): what the PR does; why it is or is not ready; which findings block merge (with location), or "none"; what could not be checked (tests not run, ticket unavailable, etc.)
3. **PR compliance table** (PR mode only): one row per item checked in phase 2a.

   | Rule | Source section | Status |
   |------|---------------|--------|
   | … | … | ✅ / ❌ / ❓ |

   Only ❌ rows also appear in the findings table.

4. **Findings table** sorted by severity, with effort column
5. **Suggested PR comment** for each finding — in the user's style from `rules/comments-style.md` (short; draft only; never posted)
6. **Verified / not verified** section

New rules learned during the review go to `lessons/lessons-inbox.md`.

---

## Optional: apply fixes (own PRs and local mode only)

After writing the verdict, ask which findings the user wants fixed.
Apply them on the task branch in the working tree; never commit.
Report `git status` and `git diff --stat`.
Never apply fixes to someone else's PR.

---

Where things live in the repos: [knowledge/codebase-map.md](../../knowledge/codebase-map.md).
