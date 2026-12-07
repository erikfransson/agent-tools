---
name: gitlab-github-etiquette
description: Use when opening or posting on GitLab or GitHub - MRs/PRs, reviews, inline comments, discussion replies, notes.
---

Guiding principles for working on GitLab and GitHub. Defaults that keep a discussion easy to follow; deviate when the situation calls for it. Drive them through their CLI (`glab`, `gh`).

## Opening an MR or PR

- **Assignee** (the person doing the work): assign the user (the authenticated `glab`/`gh` account) by default when opening an MR or PR for their work, unless specified otherwise.
- **Reviewer** (the person reviewing): leave empty by default unless the user names one.
- **Link issues**: include `Closes #XYZ` in the description when the MR or PR resolves an issue so it closes automatically on merge.

## Posting a review

- **Itemize** every point: `1. 2. 3.`, or lettered groups (`A1. A2. B1. B2.`) when points fall into categories (A bugs, B style, ...). Numbers are the handles the discussion hangs on.
- **Anchor** a point to its line when it concerns one specific line or hunk: post it as an inline comment there.
- **Collect** the general points (design, tests, naming across files) into one overview comment, itemized.

## Replying

- **Thread** the reply: use the reply function on the discussion, so the answer sits under the point it answers.
- **Cite** the original poster's labels (`1.`, `A2.`) when answering a point, in their numbering scheme, so each answer maps to its question.
- **Name** a disagreement openly, with a short reason: "I disagree with A2., it bloats the code." Pushing back is welcome; stating it keeps the thread honest.
