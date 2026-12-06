---
name: mr-status
description: Use when the user asks where the open merge requests or pull requests of a project stand, which ones wait on them, or what they have left to review.
---

Report every open merge request (GitLab) or pull request (GitHub) of the project in the current directory as a short table that answers one question per row: whose move is it?
The user reads this to see what waits on them, whether a reviewer gave their MR the go-ahead, and which MR of someone else they still owe a review.
This report is read-only, so it posts nothing, resolves nothing and merges nothing.

## Gather

On GitLab, run `python3 <skill dir>/gather_gitlab.py` from the repository, where `<skill dir>` is `~/.claude/skills/mr-status` under Claude Code, `~/.codex/skills/mr-status` under Codex, and `~/.gemini/config/skills/mr-status` under Antigravity.
It prints JSON with `me`, the user's username, and per open MR the author, branches, draft flag, merge status, conflicts, pipeline and failed jobs, requested reviewers, approvals, the last ten commit titles with times, and every comment thread with its first and last note.
On GitHub, `gh pr list --state open --json number,title,author,baseRefName,headRefName,isDraft,mergeable,reviewDecision,reviewRequests,latestReviews,statusCheckRollup,updatedAt` gives the same facts, with `gh pr view <n> --comments` for the threads of a PR whose state the list leaves unclear.

## Decide whose move it is

A **reviewer** is anyone other than the author who reviewed: an approval, a review comment with a verdict, or a thread of findings.
A review the author posted on their own MR is a **self-review**, which never counts as a go-ahead.
Read the **verdict** from the text of the latest review of each reviewer: `Accept as is` and `Accept after considering the Minor points` are a go-ahead, `Changes needed` or findings that "have to be fixed before the merge" are not.
An upvote is a reaction, not an approval.

Walk these in order for each MR, and the first that holds gives its next step:

1. **Draft**: the author takes it out of draft, after fixing failing tests or waiting for an unmerged parent when either applies.
2. **Failed pipeline**: the author fixes failing tests. **Conflicts**: the author resolves conflicts.
3. **Findings the author has not answered**: the author addresses the review. A finding counts as answered when the author replied in its thread, or a later commit title addresses it; merges of the target branch answer nothing.
4. **Findings answered since the reviewer's last word**: the reviewer re-reviews. When the author answered only by commits, the author first replies in the thread, since that reply is what tells the reviewer.
5. **Go-ahead from a reviewer and nothing newer to answer**: whoever merges, merges.
6. **No review yet**: the requested reviewer reviews, or the author requests a reviewer when none is requested.

An MR whose target branch is the source branch of another open MR is **stacked** on that parent, and merges only after it.
When the evidence is ambiguous, such as a push after a review with no reply and commit titles that do not say what they fix, take the likelier call and mark it `(?)`.

## Report

The user reads the table at a glance, so every status cell holds a word from a fixed vocabulary, never the details behind it.
Lead with the table, one row per MR, by MR number from highest down:

```text
| MR   | Title                      | Author | Target          | State         | Reviews                       | Next step               |
|------|----------------------------|--------|-----------------|---------------|-------------------------------|-------------------------|
| !129 | Scale fixes                | you    | !130 (stacked)  | draft, CI fail | none                         | you: fix failing tests  |
| !128 | Product sum in one autograd | erhart | master          | open, CI pass | you: changes requested, addressed | you: re-review      |
| !124 | Many-species hidden layers | you    | !123 (stacked)  | open, CI pass | none                          | erhart: review          |
| !123 | Fused geometry kernels     | you    | master          | open, CI pass | erhart: approved              | erhart: merge           |
```

- `Title`: at most five words.
- `Author`: the username, with `you` for the user.
- `Target`: the branch, or the parent MR with `(stacked)`.
- `State`: `draft` or `open`, then `CI pass`, `CI fail` or `CI running`, then `conflicts` when present.
- `Reviews`: each reviewer other than the author, as `<who>: approved`, `<who>: changes requested` or `<who>: changes requested, addressed`, or `none`. Self-reviews are left out.
- `Next step`: `<who>: <action>`, with the action one of `fix failing tests`, `resolve conflicts`, `mark ready`, `wait for !N`, `address review`, `reply to review`, `re-review`, `review`, `request reviewer`, `merge`. Join two with `then` when the first only unblocks the second.

Below the table, give one plain sentence for each MR whose call is marked `(?)`, and one naming any MR of someone else that requested the user's review and has none from them yet.
End with the single most useful next action.
Keep commit hashes, pipeline IDs, job names, and the content of findings out of the report.
