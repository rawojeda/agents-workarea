#!/usr/bin/env python3
"""PreToolUse guard shared by Claude Code (tool "Bash") and Bob (tool "execute_command").

Enforces the hard rules of AGENTS.md on shell commands. Deliberately small:
  - DENY: git push (any form), GitHub writes (gh pr/issue/... write verbs, gh api writes)
  - DENY: any command whose text mentions the user's private area (PRIVATE_AREA below)
  - ASK : git commit, git rebase, git reset --hard

Normalization (so the rules above cannot be dodged by syntax): git global options
(-C <path>, -c k=v, --no-pager, ...), absolute paths, env/sudo/timeout/xargs prefixes,
; && || | newlines, subshells, backticks, `bash -c '...'` and `eval`.

Input: PreToolUse JSON on stdin. Output:
  - allow: exit 0, no output
  - deny : exit 2, reason on stderr (blocks the tool call in both tools)
  - ask  : Claude Code -> exit 0 + JSON permissionDecision "ask"
           Bob hooks cannot prompt -> blocked (BOB_ASK_BEHAVIOR = "deny")

Limits: parses command text only. It cannot see git/gh calls hidden inside scripts,
interpreters (python -c, node -e) or other tools (curl to the GitHub API). The private-area
check is a plain substring match: it misses relative paths (cd ~/git-jboss && ls priv*), and it
also blocks harmless commands that merely mention the path (e.g. grep for it in a doc).
"""
import json
import os
import re
import shlex
import sys

SHELL_TOOLS = {"Bash": "claude", "execute_command": "bob"}

# Bob hooks cannot prompt. "deny" is fail-safe; "allow" falls through to Bob's own approval.
BOB_ASK_BEHAVIOR = "deny"

DENY, ASK = "deny", "ask"

# AGENTS.md hard rule 9. To work there on purpose, see guides/enforcement.md ("Lifting the private/ rule").
PRIVATE_AREA = "git-jboss/private"

SEPARATORS = re.compile(r"^[;|&()]+$")
ENV_ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
SHELLS = {"bash", "sh", "zsh", "dash", "ksh"}
KEYWORDS = {"!", "{", "}", "if", "then", "else", "elif", "fi", "do", "done", "while", "until"}
WRAPPERS = {"env", "sudo", "command", "builtin", "exec", "time", "nohup", "nice", "timeout",
            "xargs", "stdbuf", "ionice", "setsid"}
WRAPPER_VALUE_OPTS = {"xargs": {"-I", "-n", "-P", "-L", "-d", "-E", "-s"},
                      "sudo": {"-u", "-g", "-C", "-h", "-p", "-r", "-t", "-U"},
                      "env": {"-u", "-C", "-S"}}

GIT_VALUE_OPTS = {"-C", "--git-dir", "--work-tree", "--namespace", "--super-prefix", "--config-env"}
GIT_DENY = {"push", "send-pack", "http-push"}
GIT_ASK = {"commit", "rebase"}

GH_DENY = {
    "pr": {"create", "merge", "comment", "review", "edit", "close", "reopen", "ready",
           "update-branch", "lock", "unlock"},
    "issue": {"create", "comment", "edit", "close", "reopen", "delete", "transfer", "pin",
              "unpin", "lock", "unlock", "develop"},
    "release": {"create", "edit", "delete", "upload", "delete-asset"},
    "repo": {"create", "delete", "edit", "fork", "rename", "archive", "unarchive", "sync"},
    "workflow": {"run", "enable", "disable"},
    "run": {"rerun", "cancel", "delete"},
    "label": {"create", "edit", "delete", "clone"},
    "secret": {"set", "delete", "remove"},
    "variable": {"set", "delete"},
    "ssh-key": {"add", "delete"},
    "gpg-key": {"add", "delete"},
    "gist": {"create", "edit", "delete", "rename"},
    "cache": {"delete"},
}

WHY_PUSH = ("git push is human-only (AGENTS.md hard rule 1). "
            "Show the user what would be pushed; the user pushes.")
WHY_GH = ("GitHub writes are human-only (AGENTS.md hard rule 1). "
          "Draft the text in chat or in the work item; the user publishes it.")
WHY_PRIVATE = ("the user's private area is off limits (AGENTS.md hard rule 9). "
               "Use a throwaway directory under /tmp; only the user can lift this.")


def segments(cmd):
    """Split a shell command line into lists of words, one list per simple command."""
    # Backticks open/close a command substitution: treat them as separators (conservative,
    # also fires when quoted, which only over-triggers).
    cmd = cmd.replace("\\\n", " ").replace("\r", "\n").replace("\n", " ; ").replace("`", " ; ")
    lex = shlex.shlex(cmd, posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    lex.commenters = ""
    segs, cur = [], []
    for tok in lex:
        if SEPARATORS.match(tok):
            if cur:
                segs.append(cur)
            cur = []
            continue
        cur.append(tok)
    if cur:
        segs.append(cur)
    return segs


def strip_prefix(words):
    """Drop env assignments, shell keywords and wrapper commands (env, sudo, xargs, ...)."""
    i = 0
    while i < len(words):
        w = words[i]
        base = os.path.basename(w)
        if ENV_ASSIGN.match(w) or w in KEYWORDS:
            i += 1
        elif base in WRAPPERS:
            i += 1
            while i < len(words):
                opt = words[i]
                if opt.startswith("-") or ENV_ASSIGN.match(opt) or \
                        (base == "timeout" and re.match(r"^\d+[smhd]?$", opt)):
                    if opt in WRAPPER_VALUE_OPTS.get(base, ()):
                        i += 1
                    i += 1
                else:
                    break
        else:
            break
    return words[i:]


def git_decision(args):
    i, alias_cfg = 0, False
    while i < len(args):
        a = args[i]
        if a in GIT_VALUE_OPTS:
            i += 2
        elif a == "-c":
            if i + 1 < len(args) and args[i + 1].lower().startswith("alias."):
                alias_cfg = True
            i += 2
        elif a.startswith("-"):
            i += 1
        else:
            break
    if alias_cfg:
        # An inline alias could rename a denied subcommand (git -c alias.p=push p).
        return ASK, "git -c alias.* can hide a restricted subcommand"
    if i >= len(args):
        return None
    sub, rest = args[i], args[i + 1:]
    if sub in GIT_DENY:
        return DENY, WHY_PUSH
    if sub in GIT_ASK:
        return ASK, (f"git {sub} needs the user's approval (AGENTS.md hard rule 2): "
                     "show files, title and description in chat first.")
    if sub == "reset" and "--hard" in rest:
        return ASK, "git reset --hard discards work: needs the user's approval"
    return None


def gh_api_decision(args):
    method, has_body, has_input, mutation, graphql = None, False, False, False, False
    i = 0
    while i < len(args):
        a = args[i]
        if a in {"-X", "--method"}:
            method = args[i + 1].upper() if i + 1 < len(args) else ""
            i += 1
        elif a.startswith("--method="):
            method = a.split("=", 1)[1].upper()
        elif a.startswith("-X") and len(a) > 2:
            method = a[2:].upper()
        elif a in {"-f", "-F", "--field", "--raw-field"} or a.startswith(("--field=", "--raw-field=")):
            has_body = True
        elif a == "--input" or a.startswith("--input="):
            has_body = has_input = True
        if a == "graphql":
            graphql = True
        if "mutation" in a.lower():
            mutation = True
        i += 1
    if mutation or (method and method not in {"GET", "HEAD"}):
        return DENY, WHY_GH
    if has_body and method is None and (not graphql or has_input):
        return DENY, WHY_GH + " (gh api with body fields or --input is an implicit POST.)"
    return None


def gh_decision(args):
    pos, i = [], 0
    while i < len(args):
        a = args[i]
        if a in {"-R", "--repo", "--hostname"}:
            i += 2
        elif a.startswith("-"):
            i += 1
        else:
            pos.append(a)
            i += 1
    if not pos:
        return None
    if pos[0] == "api":
        return gh_api_decision(args)
    if len(pos) > 1 and pos[1] in GH_DENY.get(pos[0], ()):
        return DENY, f"gh {pos[0]} {pos[1]} writes to GitHub. " + WHY_GH
    return None


def analyze(cmd, depth=0):
    """Return a list of (decision, reason) found in the command."""
    found = []
    if depth > 4:
        return [(ASK, "command nesting too deep to analyze")]
    for seg in segments(cmd):
        words = strip_prefix(seg)
        if not words:
            continue
        base = os.path.basename(words[0])
        rest = words[1:]
        d = None
        if base in SHELLS:
            for j, a in enumerate(rest):
                if a.startswith("-") and not a.startswith("--") and "c" in a and j + 1 < len(rest):
                    found += analyze(rest[j + 1], depth + 1)
                    break
        elif base == "eval":
            found += analyze(" ".join(rest), depth + 1)
        elif base == "git":
            d = git_decision(rest)
        elif base == "gh":
            d = gh_decision(rest)
        if d:
            found.append(d)
    return found


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    tool = SHELL_TOOLS.get(data.get("tool_name"))
    cmd = (data.get("tool_input") or {}).get("command")
    if not tool or not isinstance(cmd, str):
        return 0
    if PRIVATE_AREA in cmd:
        sys.stderr.write("guard: " + WHY_PRIVATE + "\n")
        return 2
    try:
        found = analyze(cmd)
    except Exception as exc:  # fail closed only when git/gh is involved
        if re.search(r"\b(git|gh)\b", cmd):
            found = [(ASK, f"guard could not parse this command ({exc.__class__.__name__}); "
                           "ask the user before running it")]
        else:
            return 0
    if not found:
        return 0
    denies = [r for d, r in found if d == DENY]
    decision = DENY if denies else ASK
    reason = " | ".join(dict.fromkeys(denies or [r for _, r in found]))
    if decision == ASK and tool == "claude":
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": reason}}))
        return 0
    if decision == ASK and BOB_ASK_BEHAVIOR == "allow":
        return 0
    if decision == ASK:
        reason += (" Bob hooks cannot prompt, so this is blocked: show the proposal in chat; "
                   "the user runs it or changes the guard.")
    sys.stderr.write("guard: " + reason + "\n")
    return 2


if __name__ == "__main__":
    sys.exit(main())
