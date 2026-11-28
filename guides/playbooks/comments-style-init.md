# Playbook: comments-style-init

Create the personal `rules/comments-style.md` from the user's own writing. Run once per user, rerun to refresh. Never post anything.

## Output

- `rules/comments-style.md`: copy of `rules/comments-style.template.md`, filled in. Git-ignored.
- `rules/style-samples/`: raw samples. Git-ignored. Never copy their text into tracked files, PRs, Jira or chat.

```bash
mkdir -p rules/style-samples
[ -f rules/comments-style.md ] || cp rules/comments-style.template.md rules/comments-style.md
```

## Steps

1. **Ask the user** for: GitHub handle, repos to search, and optionally exported Slack/Zulip text (saved by the user into `rules/style-samples/slack.txt`, `zulip.txt`). Do not guess the handle.
2. **Collect GitHub samples** with `gh api` (GET only) into `rules/style-samples/*.json`: own replies on own PRs, inline comments and approvals on others' PRs, authored PR titles/descriptions, own commit messages. Keep only body, date, PR number and repo. Drop emails and names.
3. **Count and date** each category. If a category has fewer than about 5 samples, write "no rule, too few samples" instead of inventing one.
4. **Distil** each section of the template: default shape, 3-6 bullets, 3-6 short anonymised examples. Replace names with `[name]`, ticket numbers with `<TICKET>`, links with `<link>`.
5. **Seed section**: ask the user for 3-6 rules in their own words and keep them verbatim.
6. **Slack and Zulip**: register only (greeting, casing, acks). Skip threads with credentials, HR or personal detail. Zulip is public: apply the privacy hard rule in `AGENTS.md`.
7. **Show the result in chat** and wait for the user's OK before treating it as final.

## Checks

- No real person names, handles of other people, emails, private ticket keys or CVEs in `comments-style.md`.
- Every claim has a count or is marked as the user's own rule.
- Sign-off (`Signed-off-by`) is not decided here: follow the user's instruction per task.
