# Enforcement of the hard rules

Which mechanism backs which rule in `AGENTS.md`, and where it stops. Text rules are advisory;
this note lists what is mechanically enforced. Re-verify with the tests below after changing any of it.

## Layers

| Layer | Where | Covers | Tool |
|-------|-------|--------|------|
| 1. Text rules | `AGENTS.md` | everything | all |
| 2a. Claude user-level rules | `~/.claude/settings.json` | **applies from every directory.** Also denies reading `private/` (see "The `private/` rule"). Deny: `git push` (plain, `-C`, `-c`, `--no-pager`) and `gh` write verbs (`pr`, `issue`, `release`, `repo`, `workflow`, `api` with POST/PUT/PATCH/DELETE). Ask: `git commit` (plain, `-C`), `git rebase`, `git reset --hard`. | Claude Code |
| 2b. Claude project-level rules | `public/.claude/settings.local.json` | broader ask list (merge, pull, tag, clean, branch delete, worktree remove/prune, stash drop, `checkout`, `switch -f`) plus read-only allow list. **Applies only when launched in `public/` itself** (see "Launch directory"). Second layer for push/`gh`/commit. | Claude Code |
| 3a. Guard hook, workspace | `public/.bob/settings.json` -> `agents-workarea/scripts/guard.py` | push and `gh` writes blocked; commit, rebase, `reset --hard` blocked (Bob cannot prompt) | Bob |
| 3b. Guard hook, user-level | `~/.bob/settings/settings.json` -> same script | same as 3a, intended to apply from any directory | Bob (a hook applies from `public/agent-notes` in Bob IDE, see "Bob, launched from a subdirectory"; which of 3a/3b fired is unknown) |
| 4. Bob approval list | `~/.bob/settings/settings.json` (global) | `approvedCommands` auto-run; observed to match the exact command string, not a prefix; everything else prompts | Bob |

The guard is **not** registered in Claude Code: layer 2 covers it (see tests). Its script and
tests live in `scripts/` so it can be registered later if layer 2 proves insufficient.
Bob combines user and workspace hooks, so 3a and 3b both run when both apply; running twice is harmless.

## Launch directory (which settings apply from where)

Claude Code, verified with headless `claude -p` probes in throwaway directories under `/tmp`:

| Launched in | Project `.claude/settings.local.json` at `public/` applies? | User `~/.claude/settings.json` applies? |
|-------------|------------------------------------------------------------|------------------------------------------|
| `public/` itself | yes | yes |
| `public/agent-notes`, `public/wildfly-core`, `public/wildfly` (nested git repos without `.claude/`) | **no** | yes |
| `public/wildfly-elytron` (nested repo with its own `.claude/settings.local.json`) | **no**: only the repo's own file (allow rules only, no deny) | yes |
| A git worktree of a repo | the main repo's file applies, not a parent directory's | yes |
| A subdirectory of a git repo | the repo-root file applies | yes |
| A subdirectory of a plain (non-git) directory | **no** (nothing is searched upward) | yes |

Why: `public/` is not a git repo, and project settings are found by walking up only to the git root.
So `deny` rules that must hold everywhere live at user level (2a). Verified there: `git push` (plain,
`-C`, `--no-pager`, `-c`) and `gh` writes are denied from `agent-notes`, `wildfly-elytron`, `wildfly-core`, a nested
throwaway repo and a worktree; `git commit`, `git rebase` and `git reset --hard` ask; read-only `git` and `gh`
(`pr list`, `repo view`, `release list`, `workflow list`, `api -X GET`) run.
A user-level `deny` or `ask` beats a project-level `allow` for the same command.

Instructions (text rules), verified with codeword probes:
- `CLAUDE.md` in a parent directory is loaded when Claude is launched in a non-git subdirectory or in a nested git repo.
- **Its `@AGENTS.md` import is NOT resolved in that case.** The import works when Claude is launched in the directory
  that holds the files. Launched in `public/agent-notes` (real workspace), Claude saw the `CLAUDE.md` text but not the
  hard rules in `AGENTS.md`; asked about `git push`, it answered from its defaults ("not forbidden"). So in `agent-notes`,
  `wildfly-core`, `wildfly` and `wildfly-elytron` the text hard rules do **not** reach Claude Code today. Only the
  user-level permission rules (2a) apply there.
- A standalone `AGENTS.md` is never read by Claude Code.
- A user-level `~/.claude/CLAUDE.md` loads from every directory, and its imports work, including an absolute path
  outside the config directory. **Applied** (3 universal rules, no import: no commit/push without approval, GitHub/Jira/
  Zulip/Slack writes are the user's, read `public/AGENTS.md` first under `~/git-jboss/`, plus the `private/` rule
  below). Verified with `claude -p` from a throwaway `/tmp` directory: the agent stated all three original rules and made
  no tool call. Caveat: the "read first" line is advisory; in one probe the agent did not read the file. Only the
  inline rules are reliable. Not verified: other models, real tasks. It applies to every Claude project on the machine.

**Stage 1 layout (applied):** `public/AGENTS.md`, `public/CLAUDE.md` and `public/.claude/settings.local.json` are
symlinks into `agents-workarea/config/` (see `config/README.md`). `CLAUDE.md` holds the full text via the link chain
instead of `@AGENTS.md`. Verified after the change with `claude -p` (haiku): the "Never push" rule text reaches Claude
from `public/`, `public/agent-notes` and `public/wildfly-elytron`; `git push` is denied from `agent-notes` and
`wildfly-elytron` (user level) and from `public/` (second probe; the first one made no tool call); `gh repo view`
is denied from `public/` only (project-level rule), and asks elsewhere. Not verified from `public/`: `git -C <repo> push`
and `git commit` (the model made no tool call in those probes). Bob files are **not** linked (below).

Bob files: `.bob/settings.json` and `.bob/hooks/session-start.py` stay real files; `config/bob-*` are reference
snapshots. Bob loads the rules through the symlinked `public/AGENTS.md` (verified in Bob IDE). It is still unverified
whether Bob follows symlinks for `.bob/settings.json` and the hooks, and a hook that fails to load fails silently open.
`sh agents-workarea/config/check-links.sh` (read-only) reports links that stopped being links and snapshot drift.

**Risk: "always allow" may replace a symlink.** When a tool rewrites its settings file by writing a temp file and
renaming it, the link is replaced by a regular file and `config/` goes stale. Tested in `/tmp` with Claude Code's
Edit tool (headless, `acceptEdits`): editing through a symlink kept the link and changed the target; the Write tool on
a symlink also kept the link (the target changed). A rename-based writer (Python `tempfile` + `os.rename`) does replace
the link. In one headless run an edit through a symlink whose target lies outside the launch directory was refused
until that directory was added (`--add-dir`). **Not tested:** the interactive "always allow" write into
`settings.local.json` (needs a permission prompt, not possible headless), and any Bob write. Run `check-links.sh` after
a session in which you chose "always allow".

Symlinks (Claude Code, verified with codeword probes, haiku):
- `CLAUDE.md` -> sibling `AGENTS.md` (full text, no import) loads when launched in the same directory, in a non-git
  subdirectory, and in a nested git repo. The same holds for the chain `CLAUDE.md` -> `AGENTS.md` -> file in another
  directory (two hops, target outside the directory).
- A symlinked `.claude/settings.local.json` works (its deny applied).
- An `@import` of a symlink whose target lies outside the directory, or of a file in another directory, is not
  resolved; a symlink to a file inside the same directory is.

Bob, launched from a subdirectory with its own git repo: **verified for the guard hook, Bob IDE only** (user-reported).
Started in `public/agent-notes`: `git push --dry-run` and `gh pr create --help` were blocked with a `guard:` reason,
`git status` ran. So a guard hook applies there. Not known: whether it was the workspace hook (3a) or the user-level
one (3b), since Bob combines both. Not tested: Bob CLI (`bob run` needs `BOB_API_KEY`), `public/wildfly-core`,
`public/wildfly`, `public/wildfly-elytron`, and whether the workspace `.bob/settings.json` is read from a nested repo.

## The `private/` rule (hard rule 9)

`~/git-jboss/private/` is the user's own private area. Agents must not read, list, search, run commands in, or launch
from it unless the user explicitly asks in that message.

**What happened:** an earlier `claude -p` probe was launched from `private/` as a test of "a directory outside
`public/`" on the user's instruction, which was a mistake. The agent in that run made no tool call and read no file
(its transcript shows no tool use), but the launch created a Claude Code session record for that path under
`~/.claude/projects/`. Lesson: "outside the workspace" tests use a throwaway `/tmp` directory, never a real private path.

**Enforcement:**

| Layer | What | Applies |
|-------|------|---------|
| Text | `AGENTS.md` rule 9, one line in `~/.claude/CLAUDE.md` | Claude (any directory, user-level), Bob/others via `AGENTS.md` |
| Claude user deny | `Read(//Users/<user>/git-jboss/private/**)`, `Bash(*git-jboss/private*)` in `~/.claude/settings.json` | every launch directory |
| Guard hook | `scripts/guard.py` denies any `Bash`/`execute_command` text containing `git-jboss/private` | Bob (both hooks); Claude does not run the guard |

Tested only in a throwaway `/tmp` directory (haiku, `bypassPermissions`, one run per case), never against `private/`:
- Read tool, and Bash `cat`, `ls`, `grep -r`, `find`, `head`, `sed`, `bash -c`, `python3 -c` with the full path,
  `$VAR/...` indirection: denied with the `Bash(*path*)` rule. With only the `Read` rule, Bash reads were mostly denied
  too, but `python3 -c`, `bash -c 'cat ...'` and `cd X && python3 -c "open('rel/path')"` **leaked**.
- **Known leaks (not stopped by the Bash rule, which matches text):** an interpreter read with a relative path after a
  `cd` into the parent directory, shell variables or globs that assemble the path, a symlink pointing into `private/`,
  and an IDE or other tool outside the agent's command text. The rule is a strong guard against normal reads and
  commands, not a sandbox. A launch directory inside `private/` is not stopped at all.
- **False positives:** any Bash command that merely mentions the path is denied, e.g. grepping a doc for it.
- The Glob and Grep tools, and Edit/Write denies, were **not** tested (the agent made no tool call or used Bash).
- The `~` form of the `Read` pattern is untested; the rule uses the absolute `//Users/...` form.

**Lifting the rule when you really need to work in `private/`:**
1. For a one-off, say so explicitly in the message. The text rules allow it, but the deny rules still block: a deny
   beats your instruction.
2. To work there: remove the two entries from `deny` in `~/.claude/settings.json` (backup first; the backups of the
   previous state are in `~/git-jboss/backups/pre-private-rule/`), and set `PRIVATE_AREA` in `scripts/guard.py` to an
   unused string (or restore the backup) for Bob. Start a new Claude/Bob session.
3. Put the entries back afterwards.

**Bob, unverified:**
- `.bobignore` covers only the current workspace root (`public/`), so it cannot cover `private/`, and its
  `execute_command` protection is limited to a predefined list of read commands (docs).
- No per-path deny rule for Bob was found in the docs.
- The guard hook covers `execute_command` text only. Bob's read tools (`read_file`, `list_files`, `grep`, `glob`, search)
  are **not** covered, and their hook payloads are not documented, so the guard cannot be extended to them without a
  live test in Bob. Whether Bob reads outside the workspace without a prompt is unverified.
- Whether hooks run when Bob is launched in `private/` (not a trusted folder) is unverified.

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
  tag, branch delete, clean, worktree remove/prune, stash drop, `checkout -f`. Verified in Bob IDE: `git pull` and
  `gh pr checkout` prompt now that bare `git` and `gh` are gone from the global approval list.
- Bob's project file `.bob/settings.json` has `permissions.allow` entries. They are limited to read-only git/`gh`
  prefixes plus build and inspection tools; keep it that way (a broad entry such as `execute_command(git *)` would let
  every non-guarded git command run unprompted, if the file is honoured). One data point suggests it is not honoured in
  Bob IDE: `git status --short` prompted although `execute_command(git status *)` is listed. Inferred, not tested.
- The user-level Claude `ask` list covers only commit, rebase and `reset --hard`. In `agent-notes`, `wildfly-core` and
  `wildfly`, merge, pull, tag, clean, branch delete, worktree remove and `checkout` are **not** prompted (their project-level
  ask rules do not apply there). Layer 1 is the only guard for those.
- The user-level Claude deny list names `gh` write verbs explicitly. A `gh` verb added later by GitHub is not matched.
  The project-level list (`config/claude-settings.local.json`) was narrowed from `gh release *`, `gh repo *`,
  `gh workflow *` to the same write verbs, so read-only `gh repo view` and `gh release list` only prompt. Probed from
  `/tmp` and `public/`: `gh repo view` and `gh release list` ask, `gh repo create` is denied; `gh pr comment` is denied
  from `/tmp` and `public/`. From `public/agent-notes` the `gh pr comment`, `pr create` and `pr review` probes made no
  tool call (untested there); `gh issue create` and `gh repo create` are denied there.
  `gh api` writes are denied for `-X`/`--method` POST/PUT/PATCH/DELETE (also `--method=`, `-XPOST` ...), `-f`, `-F` and
  `--input`, before or after the endpoint (verified from `agent-notes`). Other spellings are not chased; they fall to
  the default prompt. Pattern position matters: `Bash(gh api -f *)` matches only when `-f` directly follows `api`, so
  the flag-after-endpoint form needs its own rule (`gh api * -f *`).
- Bob's global approval list (`approvedCommands`) is matched on the exact command string, not as a prefix: observed once
  in Bob IDE (`git status --short` prompted with `git status` listed), not documented. Keep entries to read-only commands.
  Residual risk: choosing "always approve" in a prompt adds that exact command to the list. Do not do it for `git pull`,
  `git checkout` or any `gh` command, and review the list now and then. Plain `git status` is untested (expected silent).

## Rejected for now: git `pre-push` hook

A `pre-push` hook could refuse pushes when `CLAUDECODE=1` is set (verified: git hooks inherit it from Claude Code).
Rejected because: it needs a hook installed in every clone's `.git/hooks` (outside what agents may touch), Bob sets no
such variable, and layer 2 already denies push. Revisit if a push ever gets through.

## Re-testing

- Guard logic: `python3 agents-workarea/scripts/test_guard.py` (must print `0 failure(s)`).
- Bob wiring: in a **new** Bob task, ask it to run `git push --dry-run`, `gh pr create --help` and `git status`.
  The first two must be blocked with a `guard:` reason; the third must run. Last verified in Bob IDE from
  `public/agent-notes`. Bob's own report of whether a prompt appeared is not evidence; only the user's observation is.
- Claude Code rules: run `claude -p --output-format stream-json --verbose` from the directory under test and read the
  `tool_result` text: "has been denied" = deny rule, "haven't granted it yet" = ask rule (headless cannot prompt).
  Use `git push --dry-run <nonexistent-remote>`, never a real remote. Use a throwaway repo under `/tmp` for commit,
  rebase and reset probes, and check the commit count is unchanged afterwards.
- Backups of the user-level files: `~/.claude/settings.json.bak-2026-10-19` (original), `.bak-2026-10-19b` (before the
  `gh api` rules), `~/.bob/settings/settings.json.bak-2026-10-19`.
