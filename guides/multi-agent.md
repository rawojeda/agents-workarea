# Multi-agent protocol

Covers: how several agents (Claude Code, Bob, ChatGPT, ...) share this workspace without colliding.
Read when: starting a work item, handing off, or running agents in parallel.

## Ownership

| Thing | Single writer | Others |
|-------|---------------|--------|
| A work item's `HANDOFF.md` | the `Owner` field | append under "Notes from other agents" only |
| Base repo (`wildfly-elytron`, `wildfly-core`, `wildfly`) | the assigned writer in `HANDOFF.md` (`Repo`/`Branch`) | read-only (read, review, investigate); do not edit |
| A worktree (if used) | the agent that created it | read-only; ask the user to reassign |
| `AGENTS.md`, `CLAUDE.md`, `rules/*` | the user | propose in `lessons/lessons-inbox.md` |
| `work-items/INDEX.md` row | the item's Owner | |

Changing an Owner needs the user's say-so and a line in the HANDOFF.

## Start

- [ ] Read `INDEX.md` and `work-items/INDEX.md` (local-only; may not exist yet), then the item's `HANDOFF.md` if it exists.
- [ ] No HANDOFF yet: create `work-items/<area>/<item>/` with `mkdir -p` (the folder is local-only and may not exist), copy `templates/HANDOFF.md` to `work-items/<area>/<item>/HANDOFF.md`, set Owner, add the `work-items/INDEX.md` row (including Repo and Branch; create the file with the header from `INDEX.md` if it does not exist).
- [ ] Check `git status` and the current branch in the target repo. If there are uncommitted changes that are not part of this task, stop and ask.
- [ ] Create a task branch in the base clone from `upstream/<base-branch>` with `git switch -c <TICKET-description>` (never work on `2.x` / `main`). Record repo, branch, base in the HANDOFF.
- [ ] (Exception): only if a second agent must edit the same repo in parallel, create a worktree instead (see Worktrees below).

## During

- [ ] Update HANDOFF as you go: status, decisions, next steps, commands, links. Not only at the end.
- [ ] Tag claims `[VERIFIED]`, `[REPORTED]` or `[INFERRED]`.
- [ ] Never act on an `[INFERRED]` or `[REPORTED]` claim from another agent without verifying it.

## Handoff to another agent

- [ ] At the end of a task, leave changes uncommitted (or propose commits per hard rule 2) and report the output of `git status` and `git diff --stat`.
- [ ] Status and "Next steps" are current; the working tree state is written down (clean / uncommitted files).
- [ ] Anything uncommitted is listed. No commits are made for the handoff's sake; commits follow hard rule 2.
- [ ] Say in the HANDOFF who the next Owner is, once the user agrees.
- [ ] The receiving agent re-verifies the key facts before relying on them.

## Worktrees (exception)

Worktrees are used only when a second agent must edit the same repo in parallel.

```
git -C <repo> worktree add ../worktrees/<repo>/<item> -b <branch> upstream/<base-branch>
```

- Never share a working tree or task branch between agents.
- Base branches: `2.x` for `wildfly-elytron`, `main` for `wildfly-core` and `wildfly`.
- Listing is fine (`git worktree list`). Removing/pruning needs approval.
- The user's own worktrees (`wildfly-elytron-worktree`, `usefullRepos/wildfly-mpjwt-wt`) are off-limits.

## Collisions on shared machine resources

| Resource | Rule |
|----------|------|
| SNAPSHOT artifacts in `~/.m2` | `mvn install` from any working tree overwrites the same coordinates for everyone. One installer at a time per SNAPSHOT, or give each item its own `-Dmaven.repo.local`. Write which in the HANDOFF. |
| Debug and HTTP ports | Global to the machine. Ports written in guides (for example 8080, 5005, 8787 in `agent-notes`) are defaults, not reservations: each agent picks its own free port (`lsof -nP -iTCP:<port> -sTCP:LISTEN`), records it in the HANDOFF and releases it when done. |
| `target/` dirs | Shared in the base clone (avoid concurrent builds in the same clone); separate per worktree when worktrees are used. |

## Two agents reviewing the same PR

PR reviews and triage live in `pr-reviews/<repo>/`, outside `work-items/`, without `work-items/INDEX.md` rows.

Separate output folders (e.g. `PR<number>/claude/` and `PR<number>/bob/`), static by default: no builds, no test runs, no worktrees. If tests are needed, the user runs them or approves each step. SNAPSHOT and port rules from the Collisions table above apply.

To compare finished reviews use [guides/playbooks/compare-reviews.md](playbooks/compare-reviews.md).

## Conflict handling

If two agents edited the same file, stop and tell the user. Do not merge or overwrite silently.
