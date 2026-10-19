# config/ — canonical copies of the workspace agent configuration

Covers: which files in `public/` are symlinks into this folder, which are snapshots, how to recreate or undo them.
Read when: a tool ignores the rules, a settings file looks stale, or after cloning/moving the workspace.

`public/` is not a git repo, so this folder is where the config is versioned.
Check the state at any time with `sh agents-workarea/config/check-links.sh` (read-only).

## Symlinked (canonical file lives here)

| Link in `public/` | Points to | Tool |
|---|---|---|
| `AGENTS.md` | `agents-workarea/config/AGENTS.md` | Bob, ChatGPT, others (symlink behaviour **unverified** for Bob) |
| `CLAUDE.md` | `AGENTS.md` | Claude Code (verified: loads full text from any launch directory) |
| `.claude/settings.local.json` | `../agents-workarea/config/claude-settings.local.json` | Claude Code (verified) |

`CLAUDE.md` must hold the full text, not `@AGENTS.md`: an import is not resolved when Claude is launched in a nested repo.

## Reference snapshots (NOT linked)

`bob-settings.json` and `bob-session-start.py` are **reference snapshots. The live files are the real ones in
`public/.bob/`.** They are plain copies because it is unverified whether Bob follows symlinks; if it does not, the guard
hook would silently stop loading. After editing a live Bob file, copy it here again (`check-links.sh` reports drift).

## Not here

- `~/.claude/settings.json` (holds a cloud project ID) and `~/.bob/settings/settings.json`: user-level, not versioned.
- `~/.claude/CLAUDE.md`: three universal rules, see `guides/enforcement.md`.
- `wildfly-elytron/.claude/settings.local.json`: repo-local, git-ignored.
- The guard script is in `../scripts/guard.py` (the Bob hook uses its absolute path).

## Recreate the links

```sh
cd ~/git-jboss/public
ln -s agents-workarea/config/AGENTS.md AGENTS.md
ln -s AGENTS.md CLAUDE.md
ln -s ../agents-workarea/config/claude-settings.local.json .claude/settings.local.json
```

Edit the canonical files in `config/` (an editor that follows the link edits the same file).

## Rollback

Pre-change regular files are in `~/git-jboss/backups/pre-symlink/` (outside `public/` and `agents-workarea/`).
To undo, per file (example for `AGENTS.md`; repeat for `CLAUDE.md` and `.claude/settings.local.json`):

```sh
cd ~/git-jboss/public
rm AGENTS.md && cp -p ~/git-jboss/backups/pre-symlink/AGENTS.md AGENTS.md
```

The backed-up `CLAUDE.md` is the old `@AGENTS.md` form; the backed-up `AGENTS.md` lacks the "Claude Code specifics"
section. To keep the newer text but drop the links, `rm` each link, then
`cp -p agents-workarea/config/AGENTS.md AGENTS.md` and `cp -p agents-workarea/config/AGENTS.md CLAUDE.md`
(note: `CLAUDE.md` as a full copy, not `@AGENTS.md`, so the rules reach nested repos).
