# Playbook: Compare reviews

Covers: consolidating independent reviews of the same PR or local branch.
Read when: asked to run `/compare-reviews` with a repo and PR number or agent folders.

## TL;DR
1. Find at least two agent reviews of the same PR or local branch and inventory them.
2. Form the union of findings and concerns; match equivalent issues across agents.
3. Classify agreement, single-agent points and disagreements.
4. Verify every item against real code at the current head SHA.
5. Write one `COMPARE.md` with a fresh verdict, comments as drafts, and verification limits.

## Purpose and inputs

Take two or more agents' `REVIEW.md` files, verify every reported problem against real code, and produce one consolidated `COMPARE.md`.
Read-only for source code and input reviews: never post, edit agents' folders or apply fixes; a later playbook handles fixes.

Inputs: `<repo> <pr-number>` uses every subfolder of `pr-reviews/<repo>/PR<number>/` that contains a `REVIEW.md`; alternatively, explicit agent folders for a PR or a local branch.
Check they concern the same PR or branch by comparing the PR number (or branch name, in local mode) in each `context.md`. If they differ, say so and stop. If fewer than two reviews exist, say so and stop.
Write `COMPARE.md` in `pr-reviews/<repo>/PR<number>/` (local mode: the task's work item folder; create the folder with `mkdir -p` if it is missing), outside the agents' folders. For explicit folders with no common parent, ask the user where to write it; if nobody can answer, use the task's work item folder and say which one you used.
Single writer: the agent running the comparison writes it and records its name and the verification head SHA.

## Model map

Change models by editing this table, as in `pr-review.md`.

| Phase | Claude Code | Codex/GPT | Bob |
|-------|-------------|-----------|-----|
| 1–3 Inventory, union, classify | sonnet | GPT-6.1-Sol | single model |
| 4 Verify | sonnet | GPT-6.1-Sol | single model |
| 5 Verdict and compliance | sonnet | GPT-6.1-Sol | single model |

If using subagents, remind each of the AGENTS.md hard rules.
The PR-ref fetch below is the explicit read-only inspection exception; subagents must not mutate git state.
Do not run builds or tests unless the user approves; follow the [Orchestration rules](pr-review.md#orchestration-rules), including worktree, SNAPSHOT and port restrictions.

## Steps and output sections

### 1 — Inventory → Agents table
For each agent record its name, tool/model if stated in the review, reviewed head SHA, verdict and severity counts. Mark missing data unknown; do not guess the model.
If SHAs differ, flag the mismatch. Fetch the PR ref and resolve its current head SHA; verify against that SHA, even when all reviews agree on an older SHA.
Use `git show <ref>:path` to read code; never switch branches in a base clone. In local mode resolve the reviewed branch's current HEAD without switching branches.
Record the resolved SHA and use that immutable SHA for every code check.

### 2 — Union → Common / only-one / disagreement points
Read only each agent's `REVIEW.md` and `findings.md` within its folder (note a missing `findings.md`); do not read other artifacts.
Collect every finding, every concern in the verified / not verified sections, and every `[INFERRED]` item, including concerns not promoted to findings.
Match items pointing at the same place and issue even when worded differently; retain each agent's attribution and severity.

### 3 — Classify → Common / only-one / disagreement points
- Agreed: both/all agents raised the issue.
- Only-one: name the sole agent that raised it.
- Disagreements: the same issue with different severity, or different overall verdicts.
For three or more agents, record partial agreement with the names of all who raised it; do not imply unanimity.

### 4 — Verify → Verified problems / refuted and unconfirmed
Read the code at the recorded head SHA for every item in the union, including concerns and `[INFERRED]` items.
- `[VERIFIED]`: real, with code evidence.
- `[REFUTED]`: not real; explain why in one line.
- `[UNCONFIRMED]`: cannot be decided statically; say what evidence is missing.
Agreed items still get a quick check; only-one and disagreement items get a careful check.
Check 🔴/🟠 individually; batch 🟡/🔵 by file, recording a result for every item.
Do not treat agreement as evidence or run builds/tests without the approval described above.

### 5 — Consolidate → Verdict / PR-compliance differences
Compute the verdict and counts from verified findings only; never copy an agent's verdict.
Use `pr-review.md`'s verdict vocabulary and severity meanings. State why the verified findings justify readiness or revision; disclose unresolved uncertainty separately.
Then compare the agents' PR-compliance tables, note differences and check their cited sources where possible. In local mode mark PR compliance not applicable.

## COMPARE.md format (in order)

Record the comparison writer and verification SHA alongside the agents table.
1. **Consolidated verdict line with counts**: e.g. `Needs revision · 🔴 1 · 🟠 0 · 🟡 0 · 🔵 0`.
2. **TL;DR** (max 8 lines): what the PR does, how many agents reviewed, what they agree on, what only one saw, what was refuted, and why it is or is not ready.
3. **Agents table**: agent (tool/model if stated), SHA, verdict, severity counts.
4. **Common points**, including named partial agreements.
5. **Only-one-agent points**, naming each agent.
6. **Disagreements**, including severity and verdict differences.
7. **Consolidated verified problems**: severity 🔴🟠🟡🔵, effort S/M/L, location at the verification SHA, status tag, and who raised each problem. Include one suggested PR comment per problem; reuse an agent's comment when good, adapting to `rules/comments-style.md` (short; draft only; never posted).
8. **Refuted and unconfirmed** items with reasons or missing evidence.
9. **PR-compliance differences**.
10. **Verified / not verified**: checked scope, evidence limits, and tests/builds not run.

Comparison finished. The user decides what to apply.
