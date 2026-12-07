# agent-tools

Skills for coding agents, written for research work: simulation and analysis codebases, publication figures, and the scientific software around them.
They run under Claude Code, Codex, and Antigravity, which all read a `SKILL.md` from a skills directory.

## Skills

- [`code-review-scientific`](#code-review-scientific): multi-agent review of a GitLab merge request in a scientific codebase.
- [`figure-polish`](#figure-polish): conventions and QA for publication figures made with matplotlib and mplpub.
- [`artefacts-style-guide`](#artefacts-style-guide): local HTML status pages that agents keep regenerating for you to view in a browser.
- [`mlip-training-initial-dataset`](#mlip-training-initial-dataset): the first training set for a machine-learned potential, sampled with foundation models before any project model exists.
- [`mlip-training-active-learning-for-stability`](#mlip-training-active-learning-for-stability): MD hunts for the failure modes of machine-learned potentials, and picking the onset frames that patch them.
- [`moonshot`](#moonshot): clean-slate, 12-month moonshot plan for a codebase, research question or idea, from 5-15 parallel lens agents.
- [`mr-status`](#mr-status): where every open merge request or pull request stands, and whose move it is.
- [`dream`](#dream): consolidate past session history into a short set of transferable facts loaded in every session.
- [`hpc-operations`](#hpc-operations): conventions for working on HPC clusters, covering quotas, directory layout, software installs, job queues, and cleanup.
- [`status-report`, `handoff`, `pickup`](#session-skills): carry session objectives through a report, a saved handoff, and a pickup.

### `code-review-scientific`

Multi-agent review of a GitLab merge request in a scientific codebase.
Weighs correctness against a small, readable diff, judges the change from the user's side as well as the developer's, and hunts for the structural simplification rather than stopping at style.
Writes the result to a `review-<MR-number>.md` file, and posts it as a single GitLab comment when asked.
Assumes the `glab` command line tool is authenticated.

### `figure-polish`

Conventions and QA for publication figures made with matplotlib and [mplpub](https://gitlab.com/materials-modeling/mplpub).
Fixed column widths of 3.4 and 6.6 inches, compact multi-panel layout, layout variants rendered side by side into one contact sheet instead of one guess per round trip.
Nothing is reported as finished until the rendered image has been looked at.

### `artefacts-style-guide`

Style guide for artefacts, self-contained local HTML pages that show the current status of a piece of work, such as learning curves of models still training.
One file per topic, rebuilt by a refresh command from tidy data files every time new results come in, and opened from `file://`.
Dark by default, a short plain summary first, charts with every axis labelled with quantity and unit, technical detail collapsed.
Nothing is reported as ready until headless Firefox screenshots at two widths have been looked at.

### `mlip-training-initial-dataset`

Builds the initial dataset for a gen-1 model when no project model exists, so a foundation model (MACE by default, NEP89 for simple systems) relaxes and samples.
One round of interview questions with defaults fixes phases, conditions, budget and families, then prototypes come from the repo, Materials Project and the literature, static families (strain, rattle, enumeration, surfaces, defects, contacts) and MD snapshots fill a set of about 100 to 300 structures of up to about 400 atoms.
Ends when an independent reviewer has checked every structure against its name and the set against the interview; DFT is left to the project.
Ships `recipes.md` with materials-agnostic snippets per family and an example dataset verifier.

### `mlip-training-active-learning-for-stability`

Active learning aimed at stability rather than accuracy: provoke every failure mode of the current models in MD and send DFT the frames where each failure starts.
Many seeds of heating ramps and holds on small cells, with every model variant at hand and dumps every 10 to 20 fs.
A ledger of failure modes per motif and model drives the next batches, and the selection takes 5 to 15 frames per mode from several independent runs.

### `moonshot`

A fully new crack at X with unlimited dev resources and 12 months, treating the current design as evidence about the problem rather than a starting point.
Grounds itself in what X is, fans out 5-15 lens agents (clean-slate rebuild, kill an assumption, obsolescence, frontier transplant, and more), then the orchestrator merges, scores and red-teams the ideas into one headline moonshot and runners-up.
Read-only: prints the plan in the terminal, and writes `moonshot-plan.md` only when asked.

### `mr-status`

A table of the open merge requests (GitLab) or pull requests (GitHub) of the current project, with target, state, author, the reviews so far and who each one waits on.
Separates self-reviews from a reviewer's go-ahead, and lists what waits on you, including reviews you still owe.
Read-only. `gather_gitlab.py` collects the facts through `glab` in one call.

### `dream`

Consolidates the session history of every local agent config directory into a short `~/.claude/DREAMED.md` of transferable facts: the conventions and procedures that still hold in a project that does not exist yet.
Import that file from your `~/.claude/CLAUDE.md` with a line `@~/.claude/DREAMED.md`.
Runs only when invoked explicitly, and writes that file plus `~/.claude/DREAMED.sources.md`, a ledger of the incidents behind each line that is never imported.

### `hpc-operations`

Conventions for operating on HPC clusters.
Covers login-node discipline, byte and inode quota safety on shared storage, project directory layout and naming, `$HOME/progs/` and `$HOME/progs/envs/` software reuse, Slurm job naming and project juggling via `scontrol`, MPS packing, and careful cleanup inside project directories.

### Session skills

Three skills that keep the thread of a session, built around objectives with stable IDs such as A1, A2, B1.
`status-report` reports the objectives, their statuses, and the blockers.
`handoff` writes objectives, current state, and local or HPC job details to `handoff.md` in the working directory.
`pickup` reads the repository README and that handoff, then restores or establishes the objectives.

## Invocation

`handoff`, `pickup`, `dream`, and `moonshot` run only when you type their name, and cost no context otherwise.
That takes two files: `disable-model-invocation: true` in the frontmatter for Claude Code, and `agents/openai.yaml` with `policy.allow_implicit_invocation: false` for Codex.
The other skills keep a trigger description and can also fire on their own.

## Examples

- [`examples/figure-polish`](examples/figure-polish): the same figure request, run without and with the `figure-polish` skill, with both scripts and both rendered figures.
- [`examples/code-review-scientific`](examples/code-review-scientific): the same dynasor commit, reviewed without and with the `code-review-scientific` skill, with both reviews.

## Install

```
git clone https://github.com/erikfransson/agent-tools.git
agent-tools/install.sh
```

`install.sh` symlinks every skill under `skills/` into `~/.claude/skills`, into `~/.codex/skills` when `~/.codex` exists, and into `~/.gemini/config/skills` when `~/.gemini` exists.
Name skills as arguments to link only those.
An existing directory with the same name is moved aside as `<name>.before-agent-tools` rather than overwritten.

## Update

```
git -C agent-tools pull
```

The symlinks pick the new content up immediately, including in a running session.
A skill added to the repo after install needs one more `install.sh <name>`.

## License

MIT, see `LICENSE`.
