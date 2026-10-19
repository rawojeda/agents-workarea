# Enforcement of the hard rules

Which mechanism backs which rule in `AGENTS.md`, and where it stops. Text rules are advisory;
this note lists what is mechanically enforced. Re-verify with the tests below after changing any of it.

## Layers

| Layer | Where | Covers | Tool |
|-------|-------|--------|------|
| 1. Text rules | `AGENTS.md` | everything | all |
| 2. Permission rules (`deny` / `ask` / `allow`) | `.claude/settings.local.json` | push and `gh` writes denied; commit, rebase, reset, merge, pull, tag, clean, branch delete, worktree remove/prune, stash drop, `checkout`, `switch -f` ask; read-only git/gh allowed | Claude Code |
| 3. Guard hook | `.bob/settings.json` -> `agents-workarea/scripts/guard.py` | push and `gh` writes blocked; commit, rebase, `reset --hard` blocked (Bob cannot prompt) | Bob only |
| 4. Bob approval list | `~/.bob/settings/settings.json` (global) | read-only prefixes auto-run, everything else prompts | Bob |

The guard is **not** registered in Claude Code: layer 2 already covers it (see tests). Its script and
tests live in `scripts/` so it can be registered later if layer 2 proves insufficient.

## Verified behavior

Claude Code, permission rules only, tested in a throwaway repo under `/tmp`:
- `git commit` prompts in all tested forms: plain, `-C <path>`, `-c k=v`, `-C a -c k=v`, `--no-pager`, inside `bash -c`.
- `git push` is denied in plain, `-C`, `-c` and `cd x && git push` forms. `git --no-pager push` is not matched by the
  basic deny pattern (it only prompted), so it has its own deny rule.
- Precedence: a matching `ask` or `deny` beats a matching `allow`. A pattern that does not match (different option
  order) falls through to `allow`: `git checkout --force` ran silently under `allow: git checkout *`. `checkout` is
  therefore not in `allow`.
- Hooks get `CLAUDE_PROJECT_DIR` = the directory Claude was launched from (not the repo root); the Bash tool does not.
  A missing hook script exits 2 and would block every Bash call. This is why the hook is not registered there.

Bob:
- `PreToolUse` on `^execute_command$` runs before Bob's approval. Exit 2 blocks and returns stderr as the reason.
  Verified in a fresh task: `git push` and `gh pr create` blocked with a `guard:` reason, `git status` ran.
- Hook changes did **not** apply to the task that was already open when the hook was added. Start a new task after
  changing hooks.
- The registered command wraps the script in `/bin/sh` with a file check: a missing script exits 0 (fail open) instead
  of Python's exit 2 (which would block every command). A syntax error in the script exits 1, also fail open.
- Bob hooks cannot prompt, so the guard turns every "ask" into a block. The user runs those commands or tells the
  agent to propose them in chat.
- Bob agents have no marker environment variable (Claude Code sets `CLAUDECODE=1`, `AI_AGENT`, ...).

## Known limits

- The guard and the permission patterns read command text only. They do not see git or `gh` calls hidden in scripts,
  `python3 -c`, `node -e`, `perl`, `curl` to the GitHub API, or an IDE's own git integration.
- Rules do not stop an agent from editing files it may write (`.git/config`, hooks, settings). Layer 1 covers that.
- `git -c alias.*` and commands the guard cannot parse are treated as "ask" (blocked in Bob).
- Not guarded by the guard, only by layer 2 in Claude Code and by Bob's approval prompt: pull, merge, cherry-pick,
  tag, branch delete, clean, worktree remove/prune, stash drop, `checkout -f`.
- Bob's project file `.bob/settings.json` has its own `permissions.allow` entries (for example `execute_command(git *)`).
  They bypass Bob's prompt. The guard still runs first, so push, `gh` writes and commit stay blocked, but every other
  git command runs unprompted.
- Bob's global approval list is exact-or-prefix matching of unknown semantics (not documented). Treat entries as
  auto-approved prefixes and keep them to read-only commands.

## Rejected for now: git `pre-push` hook

A `pre-push` hook could refuse pushes when `CLAUDECODE=1` is set (verified: git hooks inherit it from Claude Code).
Rejected because: it needs a hook installed in every clone's `.git/hooks` (outside what agents may touch), Bob sets no
such variable, and layer 2 already denies push. Revisit if a push ever gets through.

## Re-testing

- Guard logic: `python3 agents-workarea/scripts/test_guard.py` (must print `0 failure(s)`).
- Bob wiring: in a **new** Bob task, ask it to run `git push --dry-run`, `gh pr create --help` and `git status`.
  The first two must be blocked with a `guard:` reason; the third must run.
- Claude Code rules: run `claude -p` against a throwaway repo under `/tmp` with a copy of the `permissions` block, and
  inspect the transcript for "requires approval" vs "has been denied". Never test against a real repo.
