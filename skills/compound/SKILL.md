---
name: compound
description: Use at the end of a working cycle, session, or section to codify the engineering lessons it produced into a reusable per-repo note in docs/lessons/ — design decisions and why, patterns established, gotchas, tradeoffs, root-caused bugs, "how X actually works here". The compounding step of a build cycle (plan → work → review → compound). Trigger on "compound this", "what did we learn", "capture this learning", "write up this session/cycle", or proactively after finishing a substantial piece of work. Repo-local engineering knowledge — distinct from your agent's persistent memory.
---

# Compound

## Purpose

At the close of a meaningful work cycle, codify what it taught you into a
structured, searchable note in the current repo's `docs/lessons/`. Each note
compounds: the cycle did the hard thinking once; the note means the next person
(or agent, or future you) inherits the conclusion instead of re-deriving it.

This is the **compounding step** of a build cycle — plan → work → review →
**compound** — borrowed from Every's `ce-compound` and slimmed to the core idea,
native to Claude Code (no headless modes, config files, or cross-skill deps).

## What it captures (not just bugs)

Anything reusable the cycle produced:

- **Decision** — chose X over Y; the options weighed and why this one won.
- **Pattern** — a reusable approach established here; its shape and where to apply it.
- **Gotcha** — a non-obvious trap, a sharp edge, a surprising behavior.
- **How-it-works** — a piece of the system you finally understood the hard way.
- **Tradeoff** — what you gave up for what, and the conditions that would flip it.
- **Bug** — a root-caused defect: verbatim symptom, cause, fix.
- **Migration / perf** — what moved or got faster, and the lever that mattered.

## Repo-local lessons, not personal memory

Both stores are additive; they hold different things.

- Personal **memory** (your agent's persistent memory store) = facts about the user and
  how he likes to work — cross-project, about the person.
- **docs/lessons/** = engineering knowledge about THIS codebase — checked into
  git, shared with collaborators and future agents, about the project.
- A fact about the user/workflow → memory. A lesson about the code/system → here.
  If genuinely both, write the repo note and add a one-line memory pointer.

## When to use / not use

Use after finishing a substantial cycle: a feature, a refactor, a debugging
session, a design decision, a tricky integration, a migration — anything where
you now know something worth not relearning.

Skip routine work that taught you nothing new, trivial edits, or anything already
obvious from the code or the commit message. One note per durable lesson — don't
manufacture lessons to have an artifact.

## Procedure

1. Identify the lesson(s) the cycle actually produced. Scan the recent diff /
   `git log` / this conversation. If there are several, write the one or two that
   are genuinely reusable — not a play-by-play of the session.
2. Pick a short kebab-case `<slug>`. Target: `docs/lessons/<slug>.md` at the repo
   root (create the dir if absent; if the repo already keeps lessons elsewhere —
   `docs/solutions/`, `docs/decisions/`, an ADR dir — use that instead). If a
   near-duplicate note exists, UPDATE it rather than adding a second.
3. Write it with the template below. Keep it tight — fast future recall, not a
   narrative. Highest-value parts: the **reusable insight stated plainly**, real
   **file:line / commit / PR refs**, and for bugs the **verbatim error string**
   (that's what someone greps for).
4. Cross-link related lesson notes. If the lesson is really about the user or his
   workflow, put it in personal memory instead (or in addition).
5. Report the path. Do NOT commit unless asked — it rides out with the related work.

## Note template

```markdown
---
title: <the lesson, stated as a takeaway someone would search for>
type: decision | pattern | gotcha | how-it-works | tradeoff | bug | migration | perf
area: <subsystem / module>
date: <YYYY-MM-DD>
tags: [<a>, <b>]
refs: [<file:line>, <commit/PR/issue>]
---

# <Title>

## Context
What the cycle was doing — just enough to place the lesson.

## What we learned
The reusable insight, stated plainly and up front. This is the payload.

## Why / when it applies
Why it's true, and the conditions under which it holds (or would flip).

## Specifics
The concrete backing — for a decision: options considered + why this won; for a
pattern: its shape + where to use it; for a bug: verbatim symptom, root cause, and
fix with file:line.

## Apply it next time
The fastest tell that you're in this situation, and what to do.

## Dead ends (optional)
What looked right but wasn't — so the next person skips it.
```

## Optional deeper pass

For a cross-cutting lesson, spawn 1–2 read-only `Explore` subagents to confirm the
insight and find other places in the codebase it applies — then list those in the
note so the knowledge gets propagated, not stranded. Default is a single fast pass;
escalate only when the lesson clearly spans files.

## Fits with

- The natural closer after `/super-goal` or `/supervisor-lane` finishes a phase or wave.
- A scheduled multi-repo audit's confirmed findings are prime material — capture
  the *class* of bug or the *pattern* so future audits and humans recognize it on sight.
