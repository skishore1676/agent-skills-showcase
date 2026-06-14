---
name: lay-of-the-land
description: Survey a project or codebase's current state and lay it ALL out in one multi-sheet Excel workbook — a single source-of-truth overview. Builds an inventory of the project's main repeating unit (services, endpoints, jobs, lanes, models, pipelines, packages, agents — whatever recurs), plus a concepts/glossary sheet, a capabilities/guarantees sheet, and an optional recommendations layer (keep/merge/retire, road-to-goal, a prioritized actions sheet). Use this whenever the user wants to "understand the lay of the land", "see everything in one place", "map" or "triage" a repo/system into a spreadsheet, take stock before a refactor / migration / consolidation, or get one Excel that shows how all the pieces fit and where the gaps are — even if they don't explicitly say "skill" or "Excel". Produces a styled, formula-free .xlsx via a bundled openpyxl helper so every workbook looks consistent. Not for editing an existing spreadsheet's data (use the xlsx skill) or for drawing a single diagram (use a diagram skill).
---

# Lay of the Land

## What this produces

One **multi-sheet Excel workbook** that captures a project's current state so a
person can review the whole thing in one place: an **inventory** of the
project's main repeating unit, a **concepts/glossary** sheet, a
**capabilities/guarantees** sheet, and — when asked — a **recommendations
layer**. The value is not the spreadsheet mechanics (those are bundled); it is
the *triage*: deciding what the unit is, extracting it accurately, verifying it
against the real code, and presenting it so decisions get easier.

The hard, human part — knowing what to ask and what matters — stays
project-specific. This skill standardizes the **method** and the
**presentation** so you never re-derive either.

## The one idea: find the "unit"

Every project has a **repeating unit** that the owner actually reasons in:
microservices, API endpoints, data models, ETL pipelines, cron jobs, agent
lanes, React routes, Terraform modules, packages. The inventory sheet is **one
row per unit**, and choosing the right unit is the single most important
decision — it determines every column and every sheet. Pick the thing there are
*many* of, that the user talks about, and that has interesting per-instance
attributes (owner, status, dependencies, what it does, where it's wired, who it
touches). If a project has two natural units (e.g. jobs *and* lanes), give each
its own block or sheet rather than forcing them together.

## Method

Work through these phases. Skip the recommendations phase unless the user wants
recommendations, not just a map.

### 1. Orient (cheap, broad)

Read the top-level structure, the README, the key config/manifest files, and any
existing inventory-style docs. You are answering three questions: **what is the
unit, where are the units defined, and where does state/work actually live.**
Note any doc that *claims* to be the inventory — you will check it against the
code in phase 4, because such docs drift.

### 2. Name the unit and the columns

State the unit explicitly and draft the inventory columns before extracting.
Good default columns: `name · domain/owner · status (on/off, wired/stub) ·
what it does · key dependencies/inputs · where output goes · notable risk`.
Add unit-specific columns (for workflows: the stage graph + where a human is
needed; for services: the API surface + datastore; for models: source + freshness).

### 3. Fan out extraction (with a STRICT schema)

If you have subagents (the Agent tool), **fan out** — it is faster and keeps
each agent's job small enough to be accurate. Split the units across a few
agents (e.g. 4–5 units each), or split by analytical lens. Give every agent the
**exact return schema** so synthesis is transcription, not reinterpretation, and
require **verbatim identifiers + file references** so claims are checkable. A
schema template is in `references/sheet-templates.md`. If you have no subagents,
do the same extraction inline, one cluster at a time.

The schema discipline matters: agents that free-form their findings force you to
re-read everything to reconcile them. Agents that fill a fixed schema let you
paste straight into the sheet.

### 4. Verify against ground truth (do not skip)

Spot-check the **load-bearing** claims against the actual files before they enter
the workbook. Two failure modes are common and worth hunting:

- **Docs-vs-code drift** — an inventory doc, README, or comment that no longer
  matches the yaml/code. When you find it, the workbook should reflect the
  *code*, and it is worth telling the user the doc lied.
- **Declared-vs-runtime gaps** — a unit's config declares one thing but the
  runtime does another (e.g. a stage declares surface A but the supervisor routes
  it to surface B at runtime). State the runtime reality, note the nuance.

For a **deployed system** the ground truth is on the host, not just in the repo:
inspect live state too (e.g. `ssh <host>`: scheduler/launchd/cron list, the live
db/ledger, what's actually running) — the repo says what *should* run; the host
says what *does*. When you fan out, beware reading a stale checkout (a shared
working copy may sit on another branch) — read code from a known ref / the
deployed host, not whatever happens to be checked out.

A workbook that confidently prints a stale fact is worse than no workbook. Cite
`file:line` for anything a decision would hang on.

### 5. Build the workbook

Use the bundled helper `scripts/xlsx_layout.py` so every workbook looks the same
and you never hand-tune styling. It gives you titled sheets, a legend row,
section blocks, semantic color-coding, frozen panes, wrapped cells with
auto-fit row height, and zebra banding. **Use no Excel formulas** — this is a
reference document, not a model, so there is nothing to recalculate and nothing
that can throw `#REF!`. After saving, `finalize()` reloads the file to confirm
it is valid.

Requires `openpyxl` (`pip install openpyxl` if missing). Sheet titles cannot
contain `/ \ ? * [ ] :` — the helper sanitizes them, but prefer `·` or `-` as
separators.

Standard sheet set (include what fits; see `references/sheet-templates.md` for
columns and a worked example):

1. **Concepts / glossary** — the vocabulary needed to follow any conversation
   about the project. One row per concept: what it is (plain language), where it
   lives, why it matters.
2. **Inventory** — the core sheet. One row per unit, with the columns from
   phase 2. Color-code the status/risk columns.
3. **Capabilities / guarantees** — the engineering properties that make the
   system trustworthy (idempotency, fail-closed, auth, isolation…), what each
   guarantees, how, and where it's enforced. Optional for smaller projects.

### 6. Recommendations layer (only if asked)

If the user wants recommendations, fan out **analytical** agents (each a
distinct lens — e.g. keep/merge/retire, road-to-<goal>, pattern extraction),
then **cross-check their output yourself** before writing anything. Two rules:

- **Honor the project's stated philosophy.** Check the repo's CLAUDE.md, docs,
  and any memory for constraints the user has set (e.g. "never remove a safety
  gate", "prefer X over Y"). Recommendations that violate a standing principle
  are noise. Steer the agents with the constraint up front.
- **Recommendations sheet goes FIRST** (right after the lay-of-the-land sheets),
  sequenced into waves/priority, because the reader is an owner who wants the
  answer before the evidence. Put the supporting analyses (keep/merge/retire
  table, readiness/road-to-goal, conformance) in sheets behind it.

## Quality bars

- **Verify before asserting.** Unverified load-bearing claims don't go in.
- **Cite file references** for anything a decision hangs on.
- **Flag drift** you find — it's often the most useful thing you surface.
- **No silent truncation.** If you sampled or skipped units, say so in the intro
  row, so the workbook doesn't read as complete when it isn't.
- **Save a pointer.** A lay-of-the-land workbook is a durable artifact; if the
  environment has a memory, leave a one-line pointer to it and the direction it
  recommends.

## Refreshing an existing workbook

A lay-of-the-land is a living artifact — re-run it as the system evolves. To
refresh, **re-survey and regenerate** the affected sheets the same way (verify
against current code/host, then rebuild via the helper); don't hand-patch cells
one at a time. If only a few facts changed and the workbook is the source of
truth, targeted cell edits are fine (that's the `xlsx` skill) — but when the
*shape* changed (units added/retired, a milestone shipped), regenerate so the
styling and intra-sheet consistency hold. Either way, update the saved pointer.

## Files

- `scripts/xlsx_layout.py` — the reusable openpyxl styling helper. Read its
  docstring/API before building; it is the whole reason workbooks look
  consistent.
- `references/sheet-templates.md` — the fan-out return-schema template, the
  recommended columns per sheet type, and a short worked example that builds a
  two-sheet workbook with the helper. Read this when you start building.
