# Multi-agent protocol

Covers: how several agents (Claude Code, Bob, ChatGPT, ...) share this workspace without colliding.
Read when: starting a work item, handing off, or running agents in parallel.

## Ownership

| Thing | Single writer | Others |
|-------|---------------|--------|
| A work item's `HANDOFF.md` | the `Owner` field | append under "Notes from other agents" only |
| A worktree | the agent that created it | read-only; ask the user to reassign |
| `AGENTS.md`, `CLAUDE.md`, `rules/*` | the user | propose in `lessons/lessons-inbox.md` |
| `INDEX.md` row | the item's Owner | |

Changing an Owner needs the user's say-so and a line in the HANDOFF.

## Start

- [ ] Read `INDEX.md`, then the item's `HANDOFF.md` if it exists.
- [ ] No HANDOFF yet: copy `templates/HANDOFF.md` to `work-items/<area>/<item>/HANDOFF.md`, set Owner, add the `INDEX.md` row.
- [ ] Create a worktree (below) and record branch, path and base in the HANDOFF.

## During

- [ ] Update HANDOFF as you go: status, decisions, next steps, commands, links. Not only at the end.
- [ ] Tag claims `[VERIFIED]`, `[REPORTED]` or `[INFERRED]`.
- [ ] Never act on an `[INFERRED]` or `[REPORTED]` claim from another agent without verifying it.

## Handoff to another agent

- [ ] Status and "Next steps" are current; the working tree state is written down (clean / uncommitted files).
- [ ] Anything uncommitted is listed. No commits are made for the handoff's sake; commits follow hard rule 2.
- [ ] Say in the HANDOFF who the next Owner is, once the user agrees.
- [ ] The receiving agent re-verifies the key facts before relying on them.

## Worktrees

```
git -C <repo> worktree add ../worktrees/<repo>/<item> -b <branch> upstream/<base-branch>
```

- One worktree per agent per item. Never two agents in one working tree.
- Base branches: `2.x` for `wildfly-elytron`, `main` for `wildfly-core` and `wildfly`.
- Listing is fine (`git worktree list`). Removing/pruning needs approval.
- The user's own worktrees (`wildfly-elytron-worktree`, `usefullRepos/wildfly-mpjwt-wt`) are off-limits.

## Collisions on shared machine resources

| Resource | Rule |
|----------|------|
| SNAPSHOT artifacts in `~/.m2` | `mvn install` from any worktree overwrites the same coordinates for everyone. One installer at a time per SNAPSHOT, or give each item its own `-Dmaven.repo.local`. Write which in the HANDOFF. |
| Debug and HTTP ports | Global to the machine. Ports written in guides (for example 8080, 5005, 8787 in `agent-notes`) are defaults, not reservations: each agent picks its own free port (`lsof -nP -iTCP:<port> -sTCP:LISTEN`), records it in the HANDOFF and releases it when done. |
| `target/` dirs | Per worktree, so safe; do not point two agents at one. |

## Conflict handling

If two agents edited the same file, stop and tell the user. Do not merge or overwrite silently.
