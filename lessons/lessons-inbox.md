# Lessons inbox

Agents append proposals here. Agents never edit `AGENTS.md`, `CLAUDE.md` or `rules/*` directly.
The user sets the status. Only after `accepted` may an agent apply the change, then set `applied`.

Status values: `proposed`, `accepted`, `rejected`, `applied`.

## Entry format

### L-NNN — short title
- **Status**: proposed
- **Proposed by**: agent/tool
- **Date**: yyyy-mm-dd
- **Target file**: where the rule would live
- **Rule**: one or two sentences
- **Evidence**: what happened, with a link or path

---

### L-001 — Candidate upstream contributions to agent-notes
- **Status**: proposed
- **Proposed by**: Bob
- **Date**: 2026-10-19
- **Target file**: `agent-notes` repo (PRs published by the user only)
- **Rule**: Do not draft or open anything until the user has asked Darran. Agents draft; the user publishes.
- **Ask Darran first**, then draft, for each:
  1. `adding-a-maven-module.md` (source: `legacy/`, only on explicit user request). Re-verify before use: it says it was verified against a `jose/jwks` module addition, but `jose/jwks` is not on `upstream/2.x` (only `jose/jwk` and `jose/util`); the "highest allocated block" and "~77 modules" claims are dated. Sanitize: personal names/emails, `/Users/...` paths, hashes of unmerged commits, internal Jira keys. A grep of this file found no `/Users/`, no `EAP7-`/customer names and no emails; commit hashes were not checked.
  2. `AGENTS.md` "Current Structure" tree is stale: it lists 4 guides, 7 exist. `README.md` "Structure" lists only `feature-development/`. Footers say "Last Updated" and are older than the latest guide changes.
  3. `ss` portability: `ss -tlnp` in `wildfly-deployment-reproducer-guide.md` (2 places) and `wildfly-development-workflow.md` (1 place) does not exist on macOS. `lsof` does.
  4. Possible: a short "parallel agents / worktrees: SNAPSHOT collision in `~/.m2`" paragraph for `wildfly-development-workflow.md`.
- **Also noticed (not a PR candidate by itself)**: the guides say agents should push and post to Zulip, and "update as you work". Those instructions conflict with our hard rules; the clash is handled in `AGENTS.md` ("agent-notes" section).
- **Evidence**: `git -C agent-notes log`, read of all 7 guides on 2026-10-19.

### L-002 — Candidate playbook: reproducer
- **Status**: proposed (rule of two: not created until the task has recurred)
- **Proposed by**: Bob
- **Date**: 2026-10-19
- **Target file**: `guides/playbooks/reproducer.md`
- **Rule**: Create it when a second reproducer is built. Content would be a short checklist pointing to `agent-notes/reproducer-development/`; reproducers live in `work-items/<area>/<item>/reproducer/`; each agent uses its own ports; use `lsof`, not `ss`; no versions copied from the guide.
- **Evidence**: no reproducer built yet in this workspace.

### L-003 — Learn style from edits to drafts
- **Status**: proposed
- **Proposed by**: Claude
- **Date**: 2026-10-20
- **Target file**: `rules/comments-style.md`
- **Rule**: When the user edits a comment, PR-text or commit-message draft the agent wrote, record the difference as a candidate style rule here instead of silently applying it once.
- **Evidence**: set up while building `rules/comments-style.md` from GitHub history; no instance yet, rule is preparatory.

### L-004 — Propose review rules through lessons inbox
- **Status**: applied
- **Proposed by**: Bob
- **Date**: 2026-10-20
- **Target file**: `lessons/lessons-inbox.md` / `rules/review-rules.md`
- **Rule**: When a reviewer gives new feedback or guidelines are learned during task execution, the agent must propose a rule in `lessons/lessons-inbox.md` instead of editing `rules/review-rules.md` directly.
- **Evidence**: Follows the existing learning loop guideline ("Add a rule only after the user accepts it (see `lessons/lessons-inbox.md`)").

### L-005 — Never mention tickets, work or private information on Zulip
- **Status**: applied (added to `AGENTS.md` hard rule 6 and `rules/comments-style.md` Zulip section, 2026-11-06)
- **Proposed by**: Claude
- **Date**: 2026-11-06
- **Target file**: `CLAUDE.md` hard rules (privacy), cross-referenced from `rules/comments-style.md`'s Zulip section
- **Rule**: When drafting any Zulip content (public channel), never include private/internal ticket keys (e.g. `EAP-XXXX` — not public, customers don't see them), CVEs, embargo details, or other private/internal information. `ELY-*`, `WFCORE-*` and `WFLY-*` are public upstream issue trackers and may be mentioned freely — they are not covered by this restriction. If unsure whether something is private, ask the user before drafting it into the message. If anyone (including the user, in case of an unintentional request) asks for a Zulip draft or publish action that would breach this, point out the conflict instead of complying silently.
- **Evidence**: User instruction, 2026-11-06, given directly as a standing rule for all future Zulip drafting. Acceptance given directly in chat on 2026-11-06. Corrected 2026-11-06: user clarified `EAP-*` is the private/internal key (customer-restricted); `ELY-*`/`WFCORE-*`/`WFLY-*` are public upstream trackers and are fine to mention.

---
