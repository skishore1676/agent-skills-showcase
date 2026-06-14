---
name: super-goal
description: Use when the user wants an ambitious idea, feature, refactor, cleanup, investigation, or multi-phase build turned into an autonomous plan-then-execute lane with phase specs, a review gate, explicit acceptance criteria, and a final audit. Trigger on "super goal", "supergoal", "plan and ship", "end to end", "fully handle this", "run this through", "do not make me babysit", or when the work should continue through obvious next steps without hand-holding. Also trigger for "goal lane". Do not use for small one-file tasks, simple questions, pure code review, or live money/trading/auth/public-send/destructive actions that need explicit confirmation before mutation.
---

# Super Goal

## Purpose

Turn an ambitious request into a reviewable `.super-goal/` packet on disk, then
execute it phase by phase with explicit acceptance criteria, mandatory
verification commands, and a final audit.

Use this when the work is sequential and benefits from upfront planning with a
review gate — as opposed to supervisor-lane which fans out parallel workers.
The two complement each other: use super-goal for ordered phases, use
supervisor-lane inside a phase when that phase needs parallel workers.

Good fits:
- multi-phase features or migrations that follow a clear order
- deep investigations with a defined deliverable
- refactors that should be planned and verified per slice
- work that spans sessions and needs disk-backed state

Poor fits:
- small one-file tasks (just do the work)
- pure code review (use /code-review)
- parallel competing designs (use /supervisor-lane)
- live money, trading, auth, public-send, or destructive actions before explicit
  approval

## Default Workflow

1. **Classify.** If the request is small, say so and do the work directly. Use
   this skill only when planning adds real value.

2. **Resume or start.** Read `.super-goal/INDEX.md` in the target project — a
   repo may hold several goals. If an `active` goal exists, ask the user whether to
   resume it or start a new one; do not auto-resume and never clobber it. A new
   goal always gets its own slug folder. Backward-compat: a legacy bare
   `.super-goal/STATE.md` (no slug folder) counts as one existing goal — resume
   or migrate it into a slug folder, never overwrite it.

3. **Recon before planning.** Read relevant source files, git status, tests, and
   runtime surfaces before writing the plan. For production-server work, confirm
   live state rather than assuming local source is truth.

4. **Write the packet.** Pick a short kebab-case `<goal-slug>` and create
   `.super-goal/<goal-slug>/` in the target project:
   - `ROADMAP.md` — task, assumptions, risk list, phase map, acceptance criteria
   - `STATE.md` — current phase, baseline ref, proof log, gate log
   - `THINKING.md` — goals, constraints, risks, specialist skills to invoke
   - `phases/phase-N.md` — one independently verifiable phase per file
   Then upsert `.super-goal/INDEX.md` — one row per goal: slug, one-line
   description, status (`active` / `paused` / `done`), created date — and mark
   this goal `active`. Never write packet files to bare `.super-goal/`; always
   under a slug folder.

5. **Review gate.** Show the user the phase list, key assumptions, protected gates,
   and proof plan. Ask for explicit confirmation before autonomous execution if
   the lane will run unsupervised or could touch a protected surface. If the user
   already said to proceed and no protected gate is present, continue.

6. **Execute phase by phase.** Track progress in `STATE.md` and via
   TaskCreate/TaskUpdate. Complete each phase's mandatory verification before
   advancing. Stop and surface a blocker rather than silently skipping a gate.

7. **Audit and close.** Run a final audit against `ROADMAP.md` and the working
   tree. Report what changed, what was verified, what remains risky, and what
   is next. Set this goal's status to `done` in `.super-goal/INDEX.md`.

## Phase Design Rules

Every phase must have:
- one coherent deliverable
- explicit dependencies on prior phases
- acceptance criteria that can clearly pass or fail
- mandatory commands or proof checks
- required evidence in the transcript
- a stop condition if a protected gate is reached

Always include a final `Polish & Harden` or `Proof & Handoff` phase. For
runtime or server-adjacent systems, the final phase must include a live readback
or drift check and a no-mutation proof statement unless the user approved mutation.

## Protected Gates

Stop before any mutation at these boundaries unless the user has explicitly
approved that exact action. Planning, read-only inspection, local tests, and
draft artifacts may continue.

- Money, trading, orders, live accounts, broker APIs, or Sheet-backed controls
- Auth, secrets, OAuth, API keys, credentials, tokens, or production access
- Public posting, email, Telegram, Slack, GitHub publish, or external sends
- Destructive file operations, archival deletion, database writes, migrations,
  or deploys
- a production server or other live server state that may differ from local source

## Specialist Skills

Route to available Claude Code skills inside phases rather than reimplementing
their logic:
- `/supervisor-lane` for phases that require parallel workers or adversarial
  audits
- `/workflow-diagram-packets` for architecture or flow diagrams
- `/archive-prune` for cleanup and deprecation phases
- `/code-review` for validation phases
- `/deep-research` for investigation phases that need multi-source research

Record chosen skills in `THINKING.md` and reference them in the relevant phase
specs.

## Memory Handling

Do not silently update durable memory.

If the lane reveals a reusable non-obvious fact, write it to
`.super-goal/<goal-slug>/proposed-memory.md`:
- fact and evidence
- why it helps future runs
- suggested memory scope

Only update actual memory when the user explicitly asks.
