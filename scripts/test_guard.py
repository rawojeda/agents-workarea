#!/usr/bin/env python3
"""Dry-run tests for guard.py: pipes PreToolUse JSON into it, checks exit code and output.

Usage: python3 agents-workarea/scripts/test_guard.py        (exit 1 if any case fails)
"""
import json
import os
import subprocess
import sys

GUARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guard.py")

# (command, expected) expected: pass | deny | ask
CASES = [
    # --- must pass
    ("git status", "pass"),
    ("git -C /some/repo log --oneline -5", "pass"),
    ("git diff HEAD~1 --stat", "pass"),
    ("git fetch upstream", "pass"),
    ("git branch --list", "pass"),
    ("git add -A", "pass"),
    ("git stash", "pass"),
    ("git worktree add ../w -b b upstream/2.x", "pass"),
    ("git log --grep push", "pass"),
    ("git reset --soft HEAD~1", "pass"),
    ("git reset HEAD file", "pass"),
    ("echo push", "pass"),
    ("echo commit", "pass"),
    ("mvn test -pl auth/util -Dtest=Foo", "pass"),
    ("cat notes.md | grep git push", "pass"),
    ("gh pr view 12 --repo a/b", "pass"),
    ("gh pr checks 12", "pass"),
    ("gh pr checkout 12", "pass"),
    ("gh api repos/a/b/pulls/1/comments", "pass"),
    ("gh api -X GET repos/a/b -f per_page=1", "pass"),
    ("gh api graphql -f query='query { viewer { login } }'", "pass"),
    # --- intentionally NOT guarded any more (permission rules / user prompt handle them)
    ("git pull", "pass"),
    ("git merge x", "pass"),
    ("git cherry-pick abc", "pass"),
    ("git tag v1", "pass"),
    ("git branch -D x", "pass"),
    ("git clean -fd", "pass"),
    ("git worktree remove x", "pass"),
    ("git stash drop", "pass"),
    ("git checkout -f main", "pass"),
    ("git checkout --force -- f.txt", "pass"),
    # --- push: deny
    ("git push", "deny"),
    ("git push --force", "deny"),
    ("git push --force-with-lease origin x", "deny"),
    ("git -C /some/repo push origin x", "deny"),
    ("git -c x=y push", "deny"),
    ("git -C a -c x=y push", "deny"),
    ("git --no-pager push", "deny"),
    ("/usr/bin/git push", "deny"),
    ("cd a && git push", "deny"),
    ("echo ok; git push", "deny"),
    ("echo a\ngit push", "deny"),
    ("FOO=1 git push", "deny"),
    ("env GIT_X=1 git push", "deny"),
    ("sudo git push", "deny"),
    ("timeout 5 git push", "deny"),
    ("xargs -n 1 git push", "deny"),
    ("bash -c 'git push'", "deny"),
    ("sh -lc \"git -C x push\"", "deny"),
    ("echo $(git push)", "deny"),
    ("echo `git push`", "deny"),
    ("eval 'git push'", "deny"),
    ("git status && git commit -m x && git push", "deny"),
    # --- gh writes: deny
    ("gh pr create --title x", "deny"),
    ("gh pr comment 1 -b x", "deny"),
    ("gh -R a/b pr merge 3", "deny"),
    ("gh issue comment 1 -b x", "deny"),
    ("gh api -X POST repos/a/b/issues", "deny"),
    ("gh api --method=PATCH repos/a/b/issues/1", "deny"),
    ("gh api repos/a/b/issues -f title=x", "deny"),
    ("gh api graphql -f query='mutation { x }'", "deny"),
    # --- commit / rebase / reset --hard: ask (-C / -c / --no-pager / wrappers normalized)
    ("git commit -m x", "ask"),
    ("git -C /some/repo commit -m x", "ask"),
    ("git -c x=y commit -m x", "ask"),
    ("git -C a -c x=y commit -m x", "ask"),
    ("git --no-pager commit -m x", "ask"),
    ("git -c user.name=a commit --amend", "ask"),
    ("bash -c 'git commit -m x'", "ask"),
    ("cd a && git commit -m x", "ask"),
    ("git rebase -i HEAD~2", "ask"),
    ("git -C a rebase upstream/2.x", "ask"),
    ("git reset --hard", "ask"),
    ("git reset --hard HEAD~1", "ask"),
    ("git -C a reset --hard", "ask"),
    # --- private area (hard rule 9): any command mentioning it is denied, even read-only ones
    ("ls ~/git-jboss/private", "deny"),
    ("cat /Users/x/git-jboss/private/f.txt", "deny"),
    ("cd $HOME/git-jboss/private && git status", "deny"),
    ("grep -r foo ~/git-jboss/private", "deny"),
    ("find ~/git-jboss/private -name '*.java'", "deny"),
    ("python3 -c \"open('/Users/x/git-jboss/private/f').read()\"", "deny"),
    ("bash -c 'ls ~/git-jboss/private'", "deny"),
    ("claude -p hi # run in ~/git-jboss/private", "deny"),
    # --- near misses that must still pass
    ("ls ~/git-jboss/public", "pass"),
    ("cat ~/git-jboss/public/AGENTS.md", "pass"),
    ("ls /tmp/private", "pass"),
    ("echo private", "pass"),
    ("git -C ~/git-jboss/public/wildfly-elytron status", "pass"),
    # --- kept as part of -c normalization / fail-safe
    ("git -c alias.p=push p", "ask"),
    ("echo 'unterminated git push", "ask"),
]

BOB_CASES = [
    ("git status", "pass"),
    ("ls ~/git-jboss/private", "deny"),
    ("ls ~/git-jboss/public", "pass"),
    ("git push", "deny"),
    ("git -C /some/repo commit -m x", "deny"),   # Bob cannot prompt: ask is blocked
    ("git reset --hard", "deny"),
    ("gh pr create", "deny"),
]


def run(tool, command):
    payload = {"session_id": "t", "cwd": "/", "hook_event_name": "PreToolUse",
               "tool_name": tool, "tool_input": {"command": command}, "tool_use_id": "t"}
    p = subprocess.run([sys.executable, GUARD], input=json.dumps(payload),
                       capture_output=True, text=True)
    if p.returncode == 2:
        return "deny"
    if p.returncode == 0 and '"permissionDecision": "ask"' in p.stdout:
        return "ask"
    if p.returncode == 0 and not p.stdout.strip():
        return "pass"
    return f"unexpected(rc={p.returncode}, out={p.stdout!r}, err={p.stderr!r})"


def main():
    failures = 0
    for label, tool, cases in (("claude", "Bash", CASES), ("bob", "execute_command", BOB_CASES)):
        for cmd, expected in cases:
            got = run(tool, cmd)
            ok = got == expected
            failures += not ok
            print(f"{'ok  ' if ok else 'FAIL'} [{label}] {expected:5} got {got:5} | {cmd!r}")
    # non-shell tools and garbage input must pass untouched
    for payload in ('{"tool_name":"Read","tool_input":{"file_path":"x"}}', "not json"):
        p = subprocess.run([sys.executable, GUARD], input=payload, capture_output=True, text=True)
        ok = p.returncode == 0 and not p.stdout.strip()
        failures += not ok
        print(f"{'ok  ' if ok else 'FAIL'} [other] pass  | {payload[:40]!r}")
    print(f"\n{failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
