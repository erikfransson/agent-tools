---
name: moonshot
description: Take a fully new, clean-slate crack at a codebase, research question or idea, fanning out 5-15 subagents and compiling a moonshot plan.
disable-model-invocation: true
---

# Moonshot

A **moonshot** is what X would become with unlimited dev resources and 12 months, starting from a **clean slate**.
It answers "what should exist?", never "what should we fix?".
The incumbent design of X is evidence about the problem, not a starting point for the answer.

Ambition target: a mix of pure blue sky and plans a strong team could build in 12 months.
Each moonshot names which of the two it is.

The only product is the plan.
Every agent in this run reads, searches and thinks, and leaves files, code and remote state exactly as found.

## Arguments

`/moonshot <X> [instructions]`.
X is usually a codebase (default: the current directory) or a research question, but can be anything.
User instructions override the defaults below (agent count, models, lenses, output file).

## Steps

### 1. Ground

Learn what X actually is today, so the clean slate is cut against the real problem rather than a generic one.

- Codebase: read the README and layout, then the core modules. Use one Explore agent for large repos.
- Research question: what is known, the standard approaches, and where they stall. Use web search.
- Anything else: whatever sources the user points at, plus a quick search.

Write a **brief** of at most 300 words: what X is, the deeper goal X serves, who it serves, and the 3-6 **assumptions** the current approach rests on (stated as beliefs, e.g. "data arrives in batches", "the user writes the input file by hand").

Done when the brief names the deeper goal and lists the assumptions.

### 2. Diverge

Dispatch the **lens agents** in a single message so they run in parallel.
Default 8, range 5-15.
Pick lenses from the table that fit X, one lens per agent.
Use the strongest model (Opus on Claude Code) for the lenses marked Opus and a mid-tier model (Sonnet) for the rest, each at high reasoning effort.

| Lens                 | Prompt seed                                                                                  | Model  |
| -------------------- | -------------------------------------------------------------------------------------------- | ------ |
| Clean-slate rebuild  | Built today from zero with today's tools, what would it be?                                  | Opus   |
| Kill an assumption   | Take the brief's assumptions, break the most constraining one, build around the break.       | Opus   |
| Obsolescence         | What would make X unnecessary? Build that instead.                                           | Opus   |
| Frontier transplant  | Which recent paper, model, hardware or tool changes what is possible here? Search the web.   | Sonnet |
| Distant analogy      | Which system in another field (biology, logistics, markets, games) solves this shape?        | Sonnet |
| 1000x scale          | 1000x the data, users, speed or problem size. What architecture survives?                    | Sonnet |
| Zero-friction user   | The user states intent in one sentence and gets the result. What sits in between?            | Sonnet |
| Autonomous agent     | AI agents do all the work around X end to end. What does X become?                           | Sonnet |
| Platform             | X as the substrate others build on. What is the ecosystem?                                   | Sonnet |
| Scientific payoff    | Research X: which result would rewrite the textbook chapter, and what experiment gets there? | Opus   |

Each lens prompt carries the full brief, the lens, the clean-slate rule, the read-only rule, and this return format:

> Return 2-3 moonshots. For each: **name**; one-line **pitch**; **mechanism** (how it actually works, concretely); **why now** (what makes it possible in 2026 that was not before); **blue sky or buildable**; **12-month path** (3-4 milestones); **first spike** (a 2-week experiment that would show the idea holds); **killer risk**.
> An idea that fits on a normal product roadmap is a failed answer. Go bigger.

Done when every lens agent has returned.

### 3. Converge

You are the orchestrator.
Review every returned moonshot yourself.

1. Merge duplicates and look for **hybrids** where two ideas from different lenses combine into something stronger than either.
2. Score each on **leap** (how far beyond the incremental roadmap), **leverage** (how much of the deeper goal it delivers), and **path** (how credible the 12-month route is), 1-5 each.
3. Pick one **headline moonshot** and 2-4 **runners-up**, keeping at least one blue-sky and one buildable among them.
4. Dispatch one strongest-model **red-team** agent at the headline: strongest objection, the hidden assumption it relies on, and what result from the first spike would kill it. Revise the headline with what holds up.

Done when every surviving idea passes the roadmap test: no team would ship it as an ordinary planned feature.

### 4. Compile

Print the **moonshot plan** in the terminal:

1. **Headline**: name, pitch, mechanism, why now, 12-month path, first spike, red-team objection and answer.
2. **Runners-up**: name, pitch, blue sky or buildable, first spike.
3. **Score table** of all merged ideas (leap, leverage, path).
4. **Assumptions broken**: which of the brief's assumptions each top idea overturns.
5. **Next move**: the single spike to start first, and why.

Write it to `moonshot-plan.md` (or the path the user names) only when the user asks for a file.
