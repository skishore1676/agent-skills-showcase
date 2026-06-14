# agent-skills

A small, opinionated collection of portable **agent skills** — reusable
capability docs that teach a coding agent (Claude Code, Codex, and similar) how
to run a specific kind of work well. Each skill is a single `SKILL.md` with
YAML frontmatter describing when to trigger it and a body describing the method.

These favor *judgment and process* over boilerplate: how to supervise parallel
work, how to plan-then-execute an ambitious goal, how to capture what a cycle
taught you, how to map a codebase, and how to explain a system so it sticks.

## Skills

| Skill | What it does |
|-------|--------------|
| [`supervisor-lane`](skills/supervisor-lane/SKILL.md) | Supervise a complex, multi-thread project: split work into bounded worker missions, run competing designs or adversarial audits in isolated git worktrees, and synthesize results until a real stopping condition — with model-tier selection per mission. |
| [`super-goal`](skills/super-goal/SKILL.md) | Turn an ambitious request into a reviewable plan packet on disk, then execute it phase by phase with explicit acceptance criteria, a review gate, and a final audit. |
| [`compound`](skills/compound/SKILL.md) | The compounding step of a build cycle (plan → work → review → **compound**): codify what a finished cycle taught you into a searchable, repo-local lesson so the next occurrence takes minutes. |
| [`lay-of-the-land`](skills/lay-of-the-land/SKILL.md) | Survey a project into one multi-sheet Excel workbook — an inventory of its main repeating unit, a glossary, a capabilities sheet, and an optional recommendations layer. |
| [`mental-model-explainer`](skills/mental-model-explainer/SKILL.md) | Explain a system as a graspable mental model first and proof second — a few stable nouns, an old-vs-new picture for migrations, and one sentence to remember. |

## Using them

**Claude Code:** drop a skill directory into `~/.claude/skills/` (user-level) or
`.claude/skills/` (project-level). **Codex** and other harnesses: place under
that tool's skills directory. The skills are written to be harness-portable; a
few reference companion skills or built-ins (`/code-review`, diagram packets)
that compose with them but aren't required.

## Credits

`compound` adapts the core idea of [Every's `ce-compound`](https://github.com/EveryInc/compound-engineering-plugin),
slimmed to a single native skill.

## License

[MIT](LICENSE).
