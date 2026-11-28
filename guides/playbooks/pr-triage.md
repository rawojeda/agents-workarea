# Playbook: PR triage

Covers: a fast, read-only overview of every open PR of one repo, so the user can decide which to review. Never judges code quality.
Read when: asked to triage, refresh or "see what is open" in `wildfly-elytron` (default) or another repo.

## TL;DR

- One `gh` list call, no diff reading; rules (not opinions) decide type, risk, size, difficulty, status and priority.
- Output: `TRIAGE.md` (header, short table of actionable PRs, cards for the top ones, one-line groups) plus `snapshot.json` to detect changes next run.
- The "how" of a PR is read from the production diff only for 🔴/🟠 PRs or very small ones; otherwise `—`.
- Read-only: `gh` GET only. Never comment, label, assign or request reviewers.
- Next step for any PR: `/pr-review <repo> <n>`.

Arguments: `[repo]` (default `wildfly-elytron`), optional `drafts`, `bots`, `all-branches`, `quick`.

## Settings (edit here only)

| Setting | Default |
|---------|---------|
| Include drafts / bots / non-default base branches | no (each listed as a one-line group) |
| Stale after | 30 days without activity; only moves a PR to Housekeeping |
| My zones (raise priority) | OIDC, JWT/JWKS, credential store, TLS. Map to module paths using `knowledge/codebase-map.md` and the repo; mark unverified paths |
| Sensitive zones (🔒, by path) | authentication, TLS, JWT/JWKS, credentials, parsing of untrusted input |
| Model map | Claude Code: steps 1-3 haiku, step 4 sonnet. Codex/GPT: fill in. Bob: single model |

## Steps

- [ ] **1 Collect.** One call: `gh pr list --state open --json` with number, title, author, isDraft, labels, baseRefName, createdAt, updatedAt, reviewDecision, latestReviews, statusCheckRollup, mergeable, additions, deletions, files, headRefOid. Verify field names; if one fails, drop it and list it under "Not available". The user's login: `gh api user` (GET). No diffs here.
- [ ] **2 Classify (rules, no judgement).**
  - **Type** from title, description, labels and paths: ✨ feature · 🐛 bugfix · 🔧 improvement (no new capability) · ♻️ refactor · 🔒 security · 📦 dependencies · 🧪 tests · 📚 docs · ⚙️ build/CI. One main type; tags: backport, public API, compatibility. For 🔒, never repeat details of an unpublished vulnerability.
  - **Size:** lines split production / tests / other (by path); modules touched.
  - **Risk 🔒:** only when production code (not tests, poms or docs) touches a sensitive zone.
  - **Difficulty** from size and risk: 🟢 ~10 min · 🟡 ~30 min · 🟠 ~1 h · 🔴 2 h+. Up one level for a sensitive zone, public API change or no tests; down one for mechanical changes.
  - **Status:** 📝 draft · 🆕 unreviewed · 💬 in review · ✋ changes requested · 🔄 updated since last review · 🟢 partly approved (n/required) · ✅ approved (required number reached) · 🚀 ready to merge (approved, CI green, no conflicts) · ⛔ blocked (red CI, conflicts, dependency) · 💤 stale.
  - **Ball is with:** the user / author / other reviewers / blocked.
  - **User's status:** 👁 not seen · ✔ reviewed at SHA · 🔁 reviewed, new commits since · 📣 pending reply to the user.
  - **Process flags (only if wrong):** ⚠ no Jira key in title, ⚠ no Jira link, ⚠ unexpected base branch. Not raised for sync or backport PRs by maintainers, nor for dependency bumps.
- [ ] **3 Diff vs last run.** Read the previous `snapshot.json`: new, updated (new head SHA or activity), merged or closed, unchanged. If none, say "first run".
- [ ] **4 Summarise.**
  - "What and why": from title, description and commit messages, max 12 words; tag `[REPORTED]`.
  - "How": only for 🔴/🟠 PRs and PRs with very little production code: read the production diff only (skip tests), 2 to 3 lines, tag `[INFERRED]`. Otherwise `—`.
  - Per-file status (added / modified / removed) for cards: `gh api repos/<owner>/<repo>/pulls/<n>/files` (GET; verify field names). The list call only gives paths and line counts.
- [ ] **5 Priority.** First match wins; show the matching rule as the reason:
  1. ⚪ **Skip** (one-line group, not in the table): draft, bot, the user's own PR, superseded or folded into another PR (when the PR or its comments say so), or reviewed by the user at the current head with no news and nothing waiting on them.
  2. 🔴 **Review now:** ball with the user AND not stale AND (updated since the user's review, or ready to merge, or in the user's zones).
  3. 🟠 **Soon:** ball with the user AND not stale.
  4. 🧹 **Housekeeping:** stale. One line per PR with a suggested action (ping author, ask for rebase, close as superseded or folded, decide). The agent never acts. Includes stale PRs where the ball is with the user, so they stay visible.
  5. ⏳ **Waiting:** ball with the author, or blocked.
  6. 🟡 **Later:** with other reviewers, or low risk and unreviewed.
- [ ] **6 Write** `TRIAGE.md` and `snapshot.json` (format below).
- [ ] **7 Finish.** Say what was written, mention `snapshot.json`, and list the 🔴 PRs with their `/pr-review` command. Review nothing else.

## Output

Folder: `pr-reviews/<repo>/triage/` with `TRIAGE.md` and `snapshot.json` (per PR: number, head SHA, updatedAt, status, priority). Create the folder (`mkdir -p`) if it does not exist. One writer per run; the file records which agent ran it. Private agenda, never published.

`TRIAGE.md`, in this order:
1. **Header:** `N open · 🔴 a · 🟠 b · 🟡 c · ⏳ d · 🧹 e · ⚪ f` and `Since last run: +new · updated · merged or closed`.
2. **Table** of 🔴 🟠 🟡 ⏳ PRs only, sorted by priority, max 2 lines per PR. Columns: PR + title + one-line what/why | Prio | Type · Risk | Status → ball (age, approvals n/required) | Size prod / tests | Difficulty | CI. Process flags appear only when something is wrong.
3. **Cards** for 🔴 and 🟠 (max 5 lines): number, Jira key, type, base, author, age; what and why; how; files (added / modified / removed, modules); the user's history; next command.
4. **One-line groups:** Housekeeping (with suggested action), Skip, other base branches, drafts, bots, closed or merged since last run (archive candidates).
5. **Not available:** data that could not be read (for example, no checks reported is `n/a`, not green).

## Rules

- Priority comes only from the rules above; no PR is 🔴 without a stated reason.
- Never say the code is correct or incorrect: this is how the PR looks from outside.
- Tag every claim `[REPORTED]` (author or GitHub says it), `[VERIFIED]` (read directly) or `[INFERRED]`. Missing data is shown as unavailable, never guessed. Required approvals come from the docs or branch protection; if unknown, say so instead of assuming 2.
- Subagents, if used, get the AGENTS.md hard rules by name (read-only, no git writes, no posting).
- No builds, no tests, no checkouts.
