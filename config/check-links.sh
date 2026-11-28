#!/bin/sh
# Read-only. Reports whether the expected symlinks in public/ are still symlinks with the right target,
# and whether the Bob snapshots in config/ differ from the live files in .bob/.
# Usage: sh agents-workarea/config/check-links.sh   (from anywhere)

CFG=$(cd "$(dirname "$0")" && pwd)
PUB=$(cd "$CFG/../.." && pwd)
status=0

# link-path (relative to public/)  expected-readlink-target
check_link() {
    p="$PUB/$1"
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

# snapshot-in-config  live-file-relative-to-public
check_snapshot() {
    s="$CFG/$1"; l="$PUB/$2"
    if [ ! -f "$s" ]; then echo "MISSING  snapshot config/$1"; status=1
    elif [ ! -f "$l" ]; then echo "MISSING  live $2"; status=1
    elif cmp -s "$s" "$l"; then echo "OK       config/$1 == $2"
    else echo "DIFFERS  config/$1 vs $2 (live file is the real one; refresh the snapshot)"; status=1
    fi
}

# two files that must be identical (path relative to public/, path relative to config/)
check_same() {
    a="$PUB/$1"; b="$CFG/$2"
    if [ ! -f "$a" ]; then echo "MISSING  $1"; status=1
    elif [ ! -f "$b" ]; then echo "MISSING  config/$2"; status=1
    elif cmp -s "$a" "$b"; then echo "OK       $1 == config/$2"
    else echo "DIFFERS  $1 vs config/$2 (refresh the copy)"; status=1
    fi
}

check_link AGENTS.md agents-workarea/config/AGENTS.md
check_link CLAUDE.md AGENTS.md
check_link .claude/settings.local.json ../agents-workarea/config/claude-settings.local.json
check_link .bob/skills ../.agents/skills
check_snapshot bob-settings.json .bob/settings.json
check_snapshot bob-session-start.py .bob/hooks/session-start.py
check_same .claude/skills/feature-study/SKILL.md skills/feature-study/SKILL.md
check_same .agents/skills/feature-study/SKILL.md skills/feature-study/SKILL.md
check_same .claude/skills/pr-review/SKILL.md skills/pr-review/SKILL.md
check_same .agents/skills/pr-review/SKILL.md skills/pr-review/SKILL.md
check_same .claude/skills/compare-reviews/SKILL.md skills/compare-reviews/SKILL.md
check_same .agents/skills/compare-reviews/SKILL.md skills/compare-reviews/SKILL.md
check_same .claude/skills/pr-triage/SKILL.md skills/pr-triage/SKILL.md
check_same .agents/skills/pr-triage/SKILL.md skills/pr-triage/SKILL.md
check_same .claude/skills/feature-check/SKILL.md skills/feature-check/SKILL.md
check_same .agents/skills/feature-check/SKILL.md skills/feature-check/SKILL.md

EXPECTED="feature-study pr-review compare-reviews pr-triage feature-check"
for skill in $EXPECTED; do
    for prefix in .claude/skills .agents/skills agents-workarea/config/skills; do
        if [ ! -f "$PUB/$prefix/$skill/SKILL.md" ]; then
            echo "MISSING  $prefix/$skill/SKILL.md"; status=1
        fi
    done
done

# Reports are local-only, even if a file was force-added despite .gitignore.
if tracked_checks=$(git -C "$PUB/agents-workarea" ls-files -- feature-checks/ 2>/dev/null); then
    tracked_checks=$(printf '%s\n' "$tracked_checks" | sed '/^feature-checks\/\.gitkeep$/d; /^$/d')
    if [ -n "$tracked_checks" ]; then
        printf 'TRACKED  feature-check reports must remain local:\n%s\n' "$tracked_checks"
        status=1
    else
        echo "OK       feature-checks/ has no tracked reports (only .gitkeep allowed)"
    fi
else
    echo "ERROR    cannot inspect tracked feature-checks/ files"
    status=1
fi

# Registered paths (config/paths.env, overridden per key by config/paths.local.env) must exist.
# Relative values are relative to public/. Keys are read as KEY=value lines; nothing is expanded or executed.
resolve_key() {
    v=""
    for f in "$CFG/paths.env" "$CFG/paths.local.env"; do
        [ -f "$f" ] || continue
        l=$(grep "^$1=" "$f" | tail -n 1)
        [ -n "$l" ] && v=${l#*=}
    done
    printf '%s' "$v"
}
if [ -f "$CFG/paths.env" ]; then
    for key in $(grep -h '^[A-Z][A-Z0-9_]*=' "$CFG/paths.env" "$CFG/paths.local.env" 2>/dev/null | cut -d= -f1 | sort -u); do
        val=$(resolve_key "$key")
        case "$val" in
            /*) full=$val ;;
            *) full="$PUB/$val" ;;
        esac
        if [ -z "$val" ]; then
            echo "EMPTY    $key has no value"; status=1
        elif [ -e "$full" ]; then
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
