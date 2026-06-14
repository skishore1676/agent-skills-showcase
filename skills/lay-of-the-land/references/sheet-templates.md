# Sheet templates, fan-out schema, and a worked example

Read this when you start building. It gives you (1) the return schema to hand
extraction agents, (2) recommended columns per sheet, and (3) a copy-paste
example that builds a workbook with `scripts/xlsx_layout.py`.

## 1. Fan-out return schema (hand this to each extraction agent)

Give every agent the SAME strict schema and a bounded slice of units (≈4–5
each). Demand verbatim identifiers and file references so you can verify. Adapt
the fields to the unit, but keep them fixed across agents in one run.

```
For each <unit> you are assigned, return EXACTLY this block (verbatim ids; no invention):

### <unit_id> | <type> | <domain/owner>
- status: <on/off · wired vs stub/placeholder · any environment binding>
- what_it_does: <one or two sentences, the real purpose>
- inputs/deps: <what it reads or depends on; where from>
- output: <what it produces and WHERE it lands>
- human_touchpoints: <if any — when a person is needed, and how (which surface)>
- risk/effect: <live external effect? irreversible? read-only? money/public/auth?>
- evidence: <file:line references for the load-bearing claims>
If a field isn't determinable from the files, write "not specified" — don't guess.
```

For a **recommendations** run, give each agent a single lens and a strict
verdict schema, e.g. keep/merge/retire:

```
### <unit_id>
- verdict: KEEP | MERGE | RETIRE/DEFER
- rationale: <1–2 lines>
- action: <if MERGE: merge_into=<target> + what combines; if RETIRE: why + salvage; if KEEP: any tightening>
```

State any **project philosophy** up front so agents don't violate it (e.g.
"never recommend removing a safety gate; the owner keeps cheap gates on purpose").

## 2. Recommended columns per sheet

- **Concepts / glossary**: `Concept · Category · What it is (plain) · Where it lives · Why it matters`
- **Inventory** (the core): `Name · Domain/Owner · Status · What it does · Inputs/Deps · Output · [unit-specific cols] · Risk/Effect`
  - workflow/pipeline units: add `Stage graph · Machine vs human · Human gate (when/how)`
  - service/API units: add `Endpoints/surface · Datastore · Upstream/Downstream`
  - model/data units: add `Source · Freshness/SLA · Consumers`
- **Capabilities / guarantees**: `Capability · What it guarantees (plain) · How it works · Where it lives · Why it matters`
- **Recommendations** (first, if asked): `Wave/Priority · Move · Why it matters · Type · Risk/safety note`
- **Keep/Merge/Retire**: `Unit · Type · Domain · State · Verdict · Action/merge-into`
- **Road-to-<goal>**: `Unit · Blocker · What's missing · Recommended work · Readiness`

Colour the **status / verdict / readiness / risk** columns with `cell_fill=` so
the eye lands on them. Keep a one-line legend in the `title_block` intro that
says what the colours mean.

## 3. Worked example (two sheets, with the helper)

```python
import sys; sys.path.insert(0, "<skill>/scripts")
from xlsx_layout import (new_workbook, add_sheet, set_widths, title_block,
                         section, header_row, write_rows, freeze, finalize, by)

OUT = "/abs/path/project-lay-of-the-land.xlsx"
wb = new_workbook()

# --- Inventory sheet ---
ws = add_sheet(wb, "1 · Inventory")
set_widths(ws, [22, 16, 9, 46, 30])
r = title_block(ws, 5, "Acme — Service Inventory",
                "One row per service. Status: green=healthy · yellow=degraded · red=down. Verified against k8s manifests 2024-XX-XX.")
r = header_row(ws, r, ["Service", "Owner", "Status", "What it does", "Datastore"])
rows = [
    ["auth-api", "Platform", "healthy", "Issues + verifies JWTs for all clients.", "postgres:auth"],
    ["billing-worker", "Payments", "degraded", "Processes Stripe webhooks → invoices.", "postgres:billing"],
    ["legacy-cron", "—", "down", "Nightly report mailer; superseded by report-svc.", "none"],
]
data_start = r
r = write_rows(ws, r, rows, cell_fill={3: by({"healthy":"good","degraded":"warn","down":"bad"})})
freeze(ws, f"B{data_start}")   # freeze first column + the title/header rows

# --- Recommendations sheet (placed first in a real run) ---
ws2 = add_sheet(wb, "2 · Recommendations")
set_widths(ws2, [12, 44, 40, 16])
r = title_block(ws2, 4, "Acme — Recommendations", "Do top-to-bottom. No service is deleted without an owner sign-off.")
r = header_row(ws2, r, ["Priority", "Move", "Why it matters", "Type"])
recs = [
    ["P0", "Retire legacy-cron (report-svc supersedes it).", "Removes a dead nightly job + its pager noise.", "Retire"],
    ["P1", "Add a DLQ to billing-worker.", "Stops webhook loss during Stripe incidents.", "Build"],
]
r = write_rows(ws2, r, recs, cell_fill={4: by({"Retire":"bad","Build":"warn","Keep":"good"})})
freeze(ws2, "A" + str(r - len(recs)))

names, ok = finalize(wb, OUT)   # saves + reloads to verify
print("sheets:", names)
```

Notes:
- `title_block` returns the first free row; thread `r` through `header_row` and
  `write_rows` so you never hand-count rows.
- `by({...})` builds the value→colour function; add `contains=True` for substring
  matching (e.g. a verdict cell that reads "KEEP (tighten)").
- For multi-block sheets (e.g. a capabilities sheet with sub-sections), call
  `section(ws, r, ncols, "B · Sub-section")` between blocks; it returns the next row.
- No formulas anywhere — so `finalize` only needs to reload-and-check, never recalc.
