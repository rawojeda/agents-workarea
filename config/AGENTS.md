# AGENTS.md — WildFly security workspace

Tool-agnostic instructions for every agent working in this workspace (the directory containing this file).

## Hard rules

1. **Never push.** Do not run `git push`, and do not create, comment on, review, merge or edit PRs or Jira issues. Do not post to Zulip, Slack or GitHub. Draft the text in chat or in a work item instead.
2. **Never commit without approval.** Before every `git commit`:
   1. Show in chat the files changed, the proposed title and the proposed description.
   2. Wait for the user's explicit OK. Then you may run `git commit`.
   3. With several commits, stop and wait after each one.
   Never amend, rebase, reset or force-anything without the same approval.
3. **Check before committing.** Read the repo's CONTRIBUTING (via `agents-workarea/repo-notes/<repo>.md`) and `agents-workarea/rules/review-rules.md`. Report anything the change violates.
4. **Do not touch tracked upstream files outside the task.** Never leave untracked helper files, notes or logs inside `wildfly/`, `wildfly-core/` or `wildfly-elytron/`. Notes go in `agents-workarea/`.
5. **Edit on a task branch in the base clone.** Agents edit directly in the base clones (`wildfly-elytron/`, `wildfly-core/`, `wildfly/`) on a task branch, never on the default branch (`2.x` / `main`). Before the first edit: check `git status` and the current branch; if there are uncommitted changes that are not part of this task, stop and ask. Create the branch from `upstream/<base-branch>` with `git switch -c <TICKET-description>`. Never stash, reset or discard changes without approval.
6. **Privacy.** `agents-workarea/` is private. Do not copy its content into upstream commits, PRs, Jira or chat channels. Never write embargoed vulnerability, customer or private-product details into any file here. **Zulip is public:** never put private/internal ticket keys (e.g. `EAP-*`), CVEs, embargo details, or other private/internal information into a Zulip draft. `ELY-*`, `WFCORE-*` and `WFLY-*` are public upstream issue trackers and may be mentioned freely. If unsure whether something is private, ask the user before drafting it. If asked to draft or publish something to Zulip that would breach this, point out the conflict instead of complying silently.
7. **Verify, do not copy.** Versions, JDKs, ports and property names are read from the poms and `agents-workarea/environment.md` at the time they are needed. Do not hardcode them in notes.
8. **Report uncertainty.** Tag claims in handoffs and reviews as `[VERIFIED]` (checked directly), `[REPORTED]` (someone said it) or `[INFERRED]`.

## Workspace

```
wildfly-elytron  ->  wildfly-core  ->  wildfly      (each depends on the one before)
```

| Path | What | Agent access |
|------|------|--------------|
| `wildfly-elytron/` | Security framework. Default branch is `2.x`, not `main`. | read-write on a task branch; one writing agent per repo at a time |
| `wildfly-core/` | Core runtime, contains the `elytron` subsystem. | read-write on a task branch; one writing agent per repo at a time |
| `wildfly/` | Full application server. | read-write on a task branch; one writing agent per repo at a time |
| `worktrees/<repo>/<item>/` | Worktrees for parallel agents editing the same repo. | read-write (exception) |
| `agents-workarea/` | Private notes, rules, work items. Own git repo. | read-write |
| `agent-notes/` | Shared team repo. Read-only; do not edit or commit. Start at `agent-notes/INDEX.md`. | read-only |
| `usefullRepos/` | Third-party reference clones. | read-only |

Remotes: `origin` is the user's fork, `upstream` is the canonical repo. Issue keys: `ELY`, `WFCORE`, `WFLY`.
The wildfly-elytron-worktree/ directory and `usefullRepos/wildfly-mpjwt-wt` are the user's own worktrees: do not modify them.

## Where to look

- **Start of every session:** read `agents-workarea/INDEX.md`, then `agents-workarea/work-items/INDEX.md` (local-only; may not exist yet); if continuing work, read that item's `HANDOFF.md`.
- **Failure to investigate:** grep `agents-workarea/lessons/known-errors.md` for the literal error text first.
- **Build, test, debug:** `agents-workarea/guides/build-and-debug.md`.
- **Tests:** `agents-workarea/guides/testing-standards.md`.
- **Parallel work, handoff:** `agents-workarea/guides/multi-agent.md`.
- **Task recipes:** `agents-workarea/guides/playbooks/`.
- **File locations:** a `{{KEY}}` in a guide, playbook or repo-note is a path defined in `agents-workarea/config/paths.env`, overridden per key by `agents-workarea/config/paths.local.env` (gitignored, may hold absolute paths). Read both, resolve the key, then read that path (relative values are relative to the workspace root). If a key or its file is missing, say so; never guess a path. Do not hardcode a shared file location in a new note: add a key to `paths.env`. `sh agents-workarea/config/check-links.sh` checks that every registered path exists.
- **WildFly feature work** (management model or schema bumps, subsystem features, reproducers): start at `agent-notes/INDEX.md`. Check a guide's age before relying on it: `git -C agent-notes log -1 --format=%ad -- <file>`.
- **`agents-workarea/legacy/` is archived and not indexed. Never read it unless the user explicitly asks.**

## agent-notes (shared team repo)

- Read-only reference: never edit, commit or run `git pull` there.
- Its guides describe steps for the human. Their `git push`, "publish to wildfly-security-incubator" and Zulip steps are never executed by you, only drafted for the user. Their "update as you work" / "living document" instructions do not apply to you.
- If launched inside `agent-notes/`, these rules still apply; the workspace root is the directory containing `agents-workarea/`.
- If you can spawn subagents, delegate agent-notes lookups to one on a cheaper model that returns a short answer plus file references (remind it of the hard rules by name); otherwise read INDEX.md and open only the guide you need.

## Work items

- Each task lives in `agents-workarea/work-items/<area>/<item>/HANDOFF.md`, created from `agents-workarea/templates/HANDOFF.md`.
- The `HANDOFF.md` is **living**: update it during the work (status, decisions, next steps, repo and branch, useful commands, links), not only at the end.
- **Single writer per work item:** the `Owner` named in the file edits it. Other agents append to its "Notes from other agents" section only.
- **Single writer per repo:** each active work item records its target repository and branch in `HANDOFF.md` and in its row of `work-items/INDEX.md` (`Repo` and `Branch / worktree`). Only the assigned writer may edit files in that repo. Other agents may read, review or investigate but not edit that repo.
- Keep the `work-items/INDEX.md` row in sync with the handoff.
- PR reviews and triage live in `agents-workarea/pr-reviews/<repo>/`, outside `work-items/`, without `work-items/INDEX.md` rows. Local-mode reviews stay in the task's work item.
- At the end of a task, the agent leaves changes uncommitted (or proposes commits per hard rule 2) and reports the output of `git status` and `git diff --stat`.
- Work items and handoffs must not contain customer names, internal Jira keys (e.g. `EAP7-*`), private keys or third-party emails. Use placeholders such as `<customer>`, `<internal-key>`, `<email>`.

## Worktrees and parallel agents

- Worktrees are the exception, used only when a second agent must edit the same repo in parallel: `git -C <repo> worktree add ../worktrees/<repo>/<item> -b <branch> upstream/<base-branch>`. Record it in the handoff.
- Never share a working tree or task branch between agents.
- Do not run `git worktree prune/remove` or delete branches without approval.
- **Maven SNAPSHOTs are global:** `mvn install` from two working trees overwrites the same artifact in `~/.m2`. Only one agent installs a given SNAPSHOT at a time, or use a separate `-Dmaven.repo.local` per item.
- **Ports are global:** debug and HTTP ports collide between agents. Record the port you use in the handoff.

## Commit and PR conventions

The per-repo CONTRIBUTING is the source of truth; `repo-notes/` only points to it. Common to all three repos: the Jira key goes in the PR title and in commit messages, and the PR description links the Jira issue.
Sign-off (`git commit -s`) is not enforced by a bot in these repos and is not consistently used in their history: do not add or omit it on your own; follow the user's instruction.

## Learning loop

When you find a repeatable mistake, rule or error: append a proposal to `agents-workarea/lessons/lessons-inbox.md` (or a verified entry to `known-errors.md`). Never edit this file, `CLAUDE.md` or `rules/*` yourself; apply only changes the user has marked `accepted`.

## Style

Replies and drafts for the user are short and direct. For PR, Slack or Zulip text follow `agents-workarea/rules/comments-style.md`.

## Claude Code specifics

- `CLAUDE.md` is a symlink to this file, so Claude Code loads the full text from any launch directory (an `@import` is not resolved from nested repos).
- Permission rules in `.claude/settings.local.json` and `~/.claude/settings.json` back the hard rules; they are not a substitute for them. See `agents-workarea/guides/enforcement.md`.
