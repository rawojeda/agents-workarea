# agents-workarea

Private workspace for working with several AI agents (Claude Code, Bob, Codex, ...)
across several repositories. It holds the rules, guides, state and notes that agents
need, so that any agent can pick up a task where another one left off.

This README is for the human. Agents start from `AGENTS.md` in the workspace root.

## The big picture

```
workspace root (public/)
├── AGENTS.md  ->  agents-workarea/config/AGENTS.md   (symlink; rules + map)
├── CLAUDE.md  ->  AGENTS.md                          (symlink; what Claude Code loads)
├── .claude/settings.local.json  ->  config/...       (symlink; project permissions)
├── .bob/                                              (real files; Bob guard + hooks)
├── wildfly-elytron/  wildfly-core/  wildfly/          (the repos)
├── agent-notes/                                       (shared team notes, read-only)
├── usefullRepos/                                      (third-party reference clones)
└── agents-workarea/                                   (this repo)
```

Rules are written in text (`AGENTS.md`) and backed by permissions where the tools
allow it. Text tells agents what to do; permissions stop the worst mistakes.

## Hard rules in one minute

Full text in `config/AGENTS.md`. The short version:

- Agents never push and never write to GitHub, Jira, Zulip or Slack. They draft; I publish.
- Agents never commit without showing files, title and description and getting my OK.
  With several commits, they stop after each one.
- Agents work on a task branch in the repo, never on the default branch.
- No helper files or notes inside the upstream repos. Notes go here.
- No customer names, internal ticket keys, private keys or third-party emails in
  anything stored here. Use placeholders.

## Layout

| Path | Purpose |
|------|---------|
| `INDEX.md` | Map of rules, guides and playbooks. Agents read it at the start of a session. |
| `work-items/INDEX.md` | Table of open work items (local-only, git-ignored). Agents read it after `INDEX.md`. |
| `work-items/<area>/<item>/HANDOFF.md` | One folder per task, with a living handoff. |
| `pr-reviews/<repo>/` | PR reviews (`PR<n>/<agent>/`, `COMPARE.md`), `triage/` and `archive/`. Not in `work-items/INDEX.md`. |
| `feature-checks/<proposal-slug>/<agent>/<YYYY-MM-DD_HHMM>/CHECK.md` | Independent feature checks; new folder per run, no work-item INDEX row. |
| `guides/` | Build and debug, testing standards, multi-agent protocol, enforcement, playbooks. |
| `guides/playbooks/` | Short recipes per task type (PR review, compare reviews, PR triage, new ticket, feature study). |
| `rules/` | `review-rules.md` (rules learned), `comments-style.md` (my reply style, personal, see "Personal files"). |
| `lessons/` | `known-errors.md` (error -> cause -> fix) and `lessons-inbox.md` (proposals awaiting my decision, personal, see "Personal files"). |
| `repo-notes/` | One file per repo: pointer to its CONTRIBUTING plus verified gotchas. |
| `environment.md` | Verified facts about this machine (JDKs, toolchains, tools). |
| `templates/` | `HANDOFF.md` template. |
| `scripts/` | `guard.py` (Bob command guard) and its tests. |
| `config/` | Canonical `AGENTS.md` and Claude settings, Bob reference snapshots, `check-links.sh`. |
| `knowledge/` | Durable notes distilled from finished work. |
| `archive/` | Closed work items. |

## Working on a task

1. Open the agent from the workspace root. From a subdirectory, project-level
   permissions may not apply.
2. Start with a short prompt:
```
   New task: <ticket or PR>. Follow AGENTS.md. Create the work item and HANDOFF.md
   under work-items/<area>/<item>/ from the template, add its row to work-items/INDEX.md,
   and work on a task branch. Propose the plan before editing anything.
```
3. The agent creates a branch, works, and keeps `HANDOFF.md` up to date during the
   work (status, decisions, next steps, branch, commands, links), not only at the end.
4. At the end it leaves changes uncommitted or proposes commits, and reports
   `git status` and `git diff --stat`. I review in the repo as usual.
5. I commit approved changes, push, and publish anything to GitHub, Jira or Zulip.

## Switching agents

Tell the new agent:

```
Read INDEX.md, work-items/INDEX.md and the HANDOFF for <item>, then continue.
```

Only the `Owner` of a handoff edits it. Other agents append to "Notes from other
agents". Only one agent writes to a given repo at a time. If a second one must edit
the same repo in parallel, it uses a git worktree. Parallel agents also share
`~/.m2` SNAPSHOTs and ports, see `guides/multi-agent.md`.

## How the rules are enforced

Layers, from strongest to weakest (details and known gaps in `guides/enforcement.md`):

1. **Claude Code user-level settings** (`~/.claude/settings.json`): deny for push and
   GitHub writes, ask for commit, rebase and `reset --hard`. Apply in every directory.
2. **Claude Code project settings** (`.claude/settings.local.json`): extra rules,
   effective only when launched from the workspace root.
3. **Bob guard hook** (`scripts/guard.py`): blocks push and GitHub writes, and, because
   hooks cannot ask, also commit, rebase and `reset --hard`. Bob hooks can only block
   or allow, never ask.
4. **Bob approval list** (`~/.bob/settings/settings.json`): commands not listed
   prompt for approval. Do not choose "always approve" for git or gh commands.
5. **Text rules** in `AGENTS.md`.

None of these is a sandbox. Scripts, interpreters and `curl` are not inspected.

## Learning loop

When an agent finds a repeatable mistake or a useful rule, it adds an entry to
`lessons/lessons-inbox.md`. I decide. Accepted entries get promoted into
`AGENTS.md`, `rules/` or `guides/`. Agents never edit `AGENTS.md`, `CLAUDE.md` or
`rules/*` on their own, and apply only entries I have marked `accepted`.

## Related: agent-notes

`agent-notes/` is a shared team repo with guides for WildFly feature work (version
bumps, schema, reproducers). It is read-only reference here. Its steps for the human
(push, publish, Zulip) are drafted by agents, never executed. I update it manually
with `git fetch` and `git pull --ff-only`.

## Maintenance

- After a session where I chose "always allow": run `config/check-links.sh`.
- Before committing here: review the diff and grep for sensitive strings.
- Hooks and settings changes apply only to new sessions.
- Do not change enforcement or add guides until real use shows a need.
  Ideas go to `lessons/lessons-inbox.md`.

## Setting up on a new machine

Not automated yet. Recreate the symlinks from `config/README.md`, then the
user-level files (`~/.claude/settings.json`, `~/.claude/CLAUDE.md`,
`~/.bob/settings/settings.json`) by hand, and re-run the tests in
`scripts/test_guard.py`.

## Personal files (git-ignored)

`rules/comments-style.md` and `lessons/lessons-inbox.md` are personal and not tracked. Create them from the `*.template.md` next to each one. Agents don't create them on their own.

Optional: to build your own comments style from your real GitHub comments, ask an agent to follow `guides/playbooks/comments-style-init.md`. It needs your input (handle, repos, samples) and shows the result for your OK.
