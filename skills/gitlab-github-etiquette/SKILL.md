---
name: gitlab-github-etiquette
description: Use when posting on GitLab or GitHub - reviews, inline comments, discussion replies, MR/PR descriptions, notes.
---

Guiding principles for writing on GitLab and GitHub. Defaults that keep a discussion easy to follow; deviate when the situation calls for it. Drive them through their CLI (`glab`, `gh`).

## Posting a review

- **Itemize** every point: `1. 2. 3.`, or lettered groups (`A1. A2. B1. B2.`) when points fall into categories (A bugs, B style, ...). Numbers are the handles the discussion hangs on.
- **Anchor** a point to its line when it concerns one specific line or hunk: post it as an inline comment there.
- **Collect** the general points (design, tests, naming across files) into one overview comment, itemized.

## Replying

- **Thread** the reply: use the reply function on the discussion, so the answer sits under the point it answers.
- **Cite** the original poster's labels (`1.`, `A2.`) when answering a point, in their numbering scheme, so each answer maps to its question.
- **Name** a disagreement openly, with a short reason: "I disagree with A2., it bloats the code." Pushing back is welcome; stating it keeps the thread honest.
