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

EXPECTED="feature-study pr-review compare-reviews pr-triage"
for skill in $EXPECTED; do
    for prefix in .claude/skills .agents/skills agents-workarea/config/skills; do
        if [ ! -f "$PUB/$prefix/$skill/SKILL.md" ]; then
            echo "MISSING  $prefix/$skill/SKILL.md"; status=1
        fi
    done
done

[ "$status" -eq 0 ] && echo "all good" || echo "attention needed"
exit "$status"
