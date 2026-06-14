---
name: supervisor-lane
description: Use when the user wants Claude to supervise a complex multi-thread project — split work into bounded worker missions, run competing design or adversarial audits, coordinate worktrees/branches, synthesize results, and keep a primary lane on task until a real stopping condition. Trigger on "supervisor lane", "supervise this", "run this as a lane", or multi-repo/migration/architecture work too broad for one pass.
---

# Supervisor Lane

## Purpose

Run a complex project as a primary supervisor lane with independent workers.
Use this when the work is too broad, risky, or ambiguous for one pass and would
benefit from competing hypotheses, parallel implementation slices, adversarial
audits, or explicit migration gates.

Good fits:

- architecture/design convergence before implementation;
- multi-repo or integration work with separate ownership surfaces;
- reusable harness/kernel/platform work;
- migration from an existing working system to a new structure;
- work where independent audits should try to disprove the supervisor's claim.

Poor fits:

- narrow bug fixes;
- simple file edits;
- tasks where live mutation, public send, auth, trading, money movement, or
  destructive action would be required before the user's explicit approval.

If the request is small, say it does not need a lane and just do the work.

## Tool Mapping (Claude Code)

- **Workers** = subagents via the `Agent` tool. Use `run_in_background: true`
  for long independent missions so multiple workers run concurrently.
- **Worker continuity** = continue an existing worker with `SendMessage` (by
  agent id/name) instead of spawning fresh, when its context still matters.
- **Parallel file mutation** = give each implementation worker
  `isolation: "worktree"` so slices cannot collide. Read-only workers (design,
  audit, research) do not need worktrees.
- **Deterministic fan-out** = the `Workflow` tool, when a wave has a known
  shape (N finders → verify → synthesize). Invoking this skill counts as the
  opt-in for orchestration; still scale agent count to what the wave needs.
- **Lane state** = TaskCreate/TaskUpdate for the wave plan, plus a
  `.supervisor-lane/STATE.md` file in the target repo when the lane will span
  sessions. If `STATE.md` exists, resume or revise instead of starting over.

## Supervisor Contract

The supervisor remains accountable for the whole outcome. Workers produce
evidence, code, reports, or tests; they do not decide the final claim.

Before spawning workers, write down (in STATE.md or the task list):

- objective and stopping condition;
- current source of truth and branches/worktrees;
- safety boundaries and forbidden surfaces;
- expected deliverables and verification commands;
- how worker outputs will be synthesized;
- what evidence would change the plan.

## Tempo

Supervisor lanes are allowed to be patient. Let background workers run their
course; only intervene when a worker is clearly blocked, unsafe, on the wrong
branch, or drifting outside its bounded mission. Do not stop a lane because of
informal token anxiety — continue until the wave reaches its real stopping
condition, the user calls a limit, or a safety boundary requires a human decision.

## Thread Selection

Prefer continuing an existing worker (SendMessage) when its context is still
central to the slice, it is actively progressing, or it holds unresolved local
state such as an uncommitted branch or failing tests. Prefer a fresh worker
when the task is independent, needs a clean-room/adversarial view, or the old
context would bias the answer more than it helps.

Do not abandon a slow worker merely because it is quiet. Read its output
first; only nudge or replace it when it is clearly blocked, unsafe, in the
wrong tree, or drifting.

## Worker Mission Shape

Every worker gets one bounded mission. Workers cannot see this conversation —
the prompt must stand alone. Include:

- role: design, implementation, integration, adversarial audit, E2E proof, or
  synthesis;
- repo/path and starting branch (or worktree isolation);
- files/docs to read first;
- exact deliverable;
- test/verification commands;
- safety boundaries;
- commit message if code or docs change;
- instruction not to edit the supervisor's active checkout and not to merge
  back to the supervisor.

Template:

```text
You are a <role> worker for <project>. Work autonomously to completion on this
mission only.

Repo: <absolute path>
Branch: <branch> (create/switch before writing if needed)

Mission: <one clear outcome>

Read first:
- <file/doc>

Do not mutate <forbidden surfaces>. Do not print secrets.

Deliverable:
- <file/report/code behavior>
- Commit exactly your slice with message: <message>

Required verification:
- <command>
- git status --short after commit

Do not merge back. Your final message is the report the supervisor reads —
include verification output, commit hash, and any blocker, exactly.
```

## Branch And Merge Discipline

Keep each implementation slice on its own branch/worktree. Workers commit
their slices but do not merge them. The supervisor reads the worker final,
verifies the branch independently, merges in a deliberate order, reruns the
relevant tests from the integration checkout, and fixes only
integration-shaped issues in the supervisor lane.

If a worker accidentally edits the main checkout, stop and inspect before
switching branches or merging. Preserve the work; never paper over confusion
with resets or checkout rewrites.

## Useful Worker Roles

- **Blind design audit**: no current-code exposure, proposes an ideal shape.
- **Code-aware design audit**: reads the existing system, proposes a practical
  migration path.
- **Implementation slice**: owns one narrow code/docs/test change (worktree).
- **Integration bridge**: connects two systems without live mutation.
- **Adversarial audit**: tries to break the claim; severity-ordered findings
  with evidence.
- **E2E proof packet**: runs the reviewable path and produces inspectable
  artifacts.

Use multiple design workers when bias matters. Use adversarial workers before
declaring a migration or architecture ready.

## Worker Model Selection

When spawning workers, use the `model` parameter on the Agent tool to assign
the right tier. Picking the right tier avoids overpaying for simple work and
avoids under-resourcing analysis that will drive a blocking decision.

This lane is designed for `model: "fable"` at the supervisor level (the primary
conversation context). If running on a lower tier, prefer spawning Tier 3
workers for synthesis and adversarial audit steps.

### Tier 1 — Sonnet (`model: "sonnet"`)

Good for:
- Read-only research, web fetch, log/file inventory
- Simple grep/find/status/classification tasks
- Summarizing artifacts produced by other workers
- Generating boilerplate from a fully specified template

Not for: multi-step reasoning, design judgment, adversarial critique, or
anything whose output will directly determine whether the lane advances.

### Tier 2 — Opus (`model: "opus"`)

Good for:
- Implementation slices with real complexity (multi-file edits, tests)
- Code-aware design audits and integration bridge work
- E2E proof packets requiring tool use and verification commands
- Tasks where correctness matters but Fable-grade adversarial scrutiny is not
  required

Not for: pure research (Tier 1 is cheaper) or adversarial audit / final
synthesis that must survive Fable-grade skepticism (use Tier 3).

### Tier 3 — Fable (`model: "fable"`)

Good for:
- Adversarial audits (independent perspective trying to break the claim)
- Final synthesis: composing worker outputs into a single verdict
- Architecture decisions with high uncertainty and no clearly correct answer
- Any worker whose output will directly determine whether the lane halts or
  advances

Note: the primary supervisor lane already runs on Fable. Only spawn a Tier 3
worker when you need an independent Fable-grade pass — not simply because the
work feels important.

### Selection heuristic

```
Read-only or bounded lookup?                       → Tier 1 (Sonnet)
Code mutation, design judgment, verification?      → Tier 2 (Opus)
Adversarial critique, synthesis, blocking verdict? → Tier 3 (Fable)
```

When uncertain between Tier 1 and Tier 2, prefer Tier 2 — correctness matters
more than cost at mission scale. When uncertain between Tier 2 and Tier 3,
prefer Tier 2 unless the worker's verdict will directly gate the lane.

## Operating Loop

1. Establish supervisor control state (STATE.md / task list).
2. Spawn only the workers needed for the next gate — independent workers in
   one message so they run concurrently.
3. Let workers run unless clearly blocked, unsafe, or drifting.
4. Read worker finals, commits, statuses, and artifacts.
5. Verify key claims directly from files and commands — not from worker chat.
6. Synthesize one current-state verdict: proven / shape-only / blocked / next.
7. Start the next wave only after the gate is clear.

Do not confuse "tests passed" with "migration ready." Require evidence tied to
the real source of truth: runtime readback, fixtures, receipts, logs, or
generated artifacts.

## No-Handoff-Until-Terminal

Treat quiet workers as active until read and proven blocked, unsafe, on the
wrong branch, drifting, or expired. A worker is terminal only when it has a
final artifact or report, a commit hash if it changed files, exact
verification results or an exact blocker, and post-commit git status.

For runner/workflow/migration claims, do not accept a chat final as completion
evidence — require receipt, artifact, and readback proof. For a production server
readiness, include the live host path, commit, command, output status,
artifact paths, and readback; otherwise label the result a fixture or local
audit.

Close a wave only after every worker is terminal and every safe next step has
been taken, or a named the user decision gate is the true blocker.

## Gate Language

- **concept**: design is coherent, no executable proof;
- **skeleton**: abstractions exist, core execution incomplete;
- **fixture shadow**: deterministic local proof, no live readback;
- **live-readonly**: reads current runtime/surface without mutation;
- **dual-run**: old and new paths run side by side with receipts;
- **owned execution**: new path is allowed to drive the lane;
- **blocked**: unsafe or unproven until named fixes land.

## Safety Rules

Keep explicit the user approval gates for:

- money, trading, deployment, or account changes;
- auth, tokens, credentials, and secrets;
- public publishing, email, Telegram sends, or external messages;
- destructive file changes;
- live runtime mutation;
- operator-surface writes such as a shared knowledge vault unless approved.

For runtime systems, distinguish tracked source from live runtime truth
(a production server). When a worker uses local fixtures, label the result fixture shadow
unless a live read-only readback actually happened.

## Closeout

For migration/cutover waves, run a final hygiene pass: decide whether the
integrated branch belongs on `main`; classify remaining dirt (related source,
unrelated source, runtime artifact, debris) and commit/ignore/archive/explain
it; verify local and live machines are on the intended branch/commit; verify
live entrypoints (launchd, cron, runners, dashboards) point at the new path.

End every wave with: branches/worktrees used; commits and artifacts;
verification commands and results; current readiness classification; next
wave of worker missions if continuing; any decision that still belongs to
the user.
