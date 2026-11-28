#!/bin/sh
# Read-only. Reports whether the expected symlinks in public/ are still symlinks with the right target,
# whether the Bob snapshots in config/ differ from the live files, whether the skill copies match,
# and whether every path registered in config/paths.env exists.
# Every location is read from config/paths.env (overridden per key by config/paths.local.env);
# only the skill names below are listed here.
# Usage: sh agents-workarea/config/check-links.sh   (from anywhere)

CFG=$(cd "$(dirname "$0")" && pwd)
PUB=$(cd "$CFG/../.." && pwd)
status=0

EXPECTED="feature-study pr-review compare-reviews pr-triage feature-check"

# Value of KEY: paths.env, then paths.local.env (the later file wins). Read as KEY=value lines; nothing is expanded.
resolve_key() {
    v=""
    for f in "$CFG/paths.env" "$CFG/paths.local.env"; do
        [ -f "$f" ] || continue
        l=$(grep "^$1=" "$f" | tail -n 1)
        [ -n "$l" ] && v=${l#*=}
    done
    printf '%s' "$v"
}

# Absolute path of a value (relative values are relative to public/)
abs() {
    case "$1" in
        /*) printf '%s' "$1" ;;
        *) printf '%s/%s' "$PUB" "$1" ;;
    esac
}

# Resolve every key used below. A key that is not defined is reported and fails the run;
# the checks that need it are skipped. (Set status here, not inside $(...), which is a subshell.)
need() {
    eval "$2=\$(resolve_key \"$1\")"
    if [ -z "$(eval "printf '%s' \"\$$2\"")" ]; then
        echo "EMPTY    key $1 is not defined in config/paths.env"
        status=1
    fi
}

need WORKSPACE_AGENTS_MD AGENTS_MD
need WORKSPACE_CLAUDE_MD CLAUDE_MD
need WORKSPACE_CLAUDE_SETTINGS CLAUDE_SETTINGS
need WORKSPACE_CLAUDE_SKILLS_DIR CLAUDE_SKILLS
need WORKSPACE_AGENTS_SKILLS_DIR AGENTS_SKILLS
need WORKSPACE_BOB_SKILLS BOB_SKILLS
need WORKSPACE_BOB_SETTINGS BOB_SETTINGS
need WORKSPACE_BOB_SESSION_START_HOOK BOB_HOOK
need WORKAREA_CONFIG_AGENTS_MD CFG_AGENTS_MD
need WORKAREA_CONFIG_CLAUDE_SETTINGS CFG_CLAUDE_SETTINGS
need WORKAREA_CONFIG_BOB_SETTINGS CFG_BOB_SETTINGS
need WORKAREA_CONFIG_BOB_SESSION_START CFG_BOB_HOOK
need WORKAREA_SKILLS_DIR CFG_SKILLS
need WORKAREA_REPO WORKAREA

# link-path  expected-readlink-target
check_link() {
    p=$(abs "$1")
    if [ -L "$p" ]; then
        t=$(readlink "$p")
        if [ "$t" = "$2" ] && [ -e "$p" ]; then
            echo "OK       $1 -> $t"
        elif [ "$t" = "$2" ]; then
            echo "BROKEN   $1 -> $t (target missing)"; status=1
        else
            echo "WRONG    $1 -> $t (expected $2)"; status=1
        fi
    elif [ -e "$p" ]; then
        echo "REPLACED $1 is a regular file now (a tool may have rewritten it); config/ copy may be stale"; status=1
    else
        echo "MISSING  $1"; status=1
    fi
}

# two files whose content must be identical; $3 says which one is the real one when they differ
check_same() {
    a=$(abs "$1"); b=$(abs "$2")
    if [ ! -f "$a" ]; then echo "MISSING  $1"; status=1
    elif [ ! -f "$b" ]; then echo "MISSING  $2"; status=1
    elif cmp -s "$a" "$b"; then echo "OK       $1 == $2"
    else echo "DIFFERS  $1 vs $2 ($3)"; status=1
    fi
}

# Symlinks: the relative target is derived from the registered locations.
[ -n "$AGENTS_MD" ] && [ -n "$CFG_AGENTS_MD" ] && check_link "$AGENTS_MD" "$CFG_AGENTS_MD"
[ -n "$CLAUDE_MD" ] && [ -n "$AGENTS_MD" ] && check_link "$CLAUDE_MD" "$AGENTS_MD"
[ -n "$CLAUDE_SETTINGS" ] && [ -n "$CFG_CLAUDE_SETTINGS" ] && check_link "$CLAUDE_SETTINGS" "../$CFG_CLAUDE_SETTINGS"
[ -n "$BOB_SKILLS" ] && [ -n "$AGENTS_SKILLS" ] && check_link "$BOB_SKILLS" "../$AGENTS_SKILLS"

# Bob snapshots in config/ against the live files (the live file is the real one)
[ -n "$CFG_BOB_SETTINGS" ] && [ -n "$BOB_SETTINGS" ] && \
    check_same "$CFG_BOB_SETTINGS" "$BOB_SETTINGS" "live file is the real one; refresh the snapshot"
[ -n "$CFG_BOB_HOOK" ] && [ -n "$BOB_HOOK" ] && \
    check_same "$CFG_BOB_HOOK" "$BOB_HOOK" "live file is the real one; refresh the snapshot"

# Skill copies: config/skills is the canonical copy
if [ -n "$CFG_SKILLS" ] && [ -n "$CLAUDE_SKILLS" ] && [ -n "$AGENTS_SKILLS" ]; then
    for skill in $EXPECTED; do
        for prefix in "$CLAUDE_SKILLS" "$AGENTS_SKILLS"; do
            check_same "$prefix/$skill/SKILL.md" "$CFG_SKILLS/$skill/SKILL.md" "refresh the copy"
        done
    done
fi

# Reports are local-only, even if a file was force-added despite .gitignore.
if [ -n "$WORKAREA" ]; then
    if tracked_checks=$(git -C "$(abs "$WORKAREA")" ls-files -- feature-checks/ 2>/dev/null); then
        if [ -n "$tracked_checks" ]; then
            printf 'TRACKED  feature-check reports must remain local:\n%s\n' "$tracked_checks"
            status=1
        else
            echo "OK       feature-checks/ has no tracked files"
        fi
    else
        echo "ERROR    cannot inspect tracked feature-checks/ files"
        status=1
    fi
fi

# Registered paths must exist. Keys are read as KEY=value lines; nothing is expanded or executed.
if [ -f "$CFG/paths.env" ]; then
    for key in $(grep -h '^[A-Z][A-Z0-9_]*=' "$CFG/paths.env" "$CFG/paths.local.env" 2>/dev/null | cut -d= -f1 | sort -u); do
        val=$(resolve_key "$key")
        if [ -z "$val" ]; then
            echo "EMPTY    $key has no value"; status=1
        elif [ -e "$(abs "$val")" ] || [ -L "$(abs "$val")" ]; then
            echo "OK       $key -> $val"
        else
            echo "MISSING  $key -> $val (set it in config/paths.local.env or clone the repo)"; status=1
        fi
    done
else
    echo "MISSING  config/paths.env"; status=1
fi

[ "$status" -eq 0 ] && echo "all good" || echo "attention needed"
exit "$status"
