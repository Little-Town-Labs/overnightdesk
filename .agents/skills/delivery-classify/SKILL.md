---
name: "delivery-classify"
description: "Classify active feature work on three axes (context × scale × risk) and confirm brownfield evidence gate before any delegation."
compatibility: "Requires spec-kit project structure; brownfield feature/system work requires codebase-memory-mcp indexed. Classification uses the accountable-lead assignment in configuration/model-roles.toml."
metadata:
  author: "development-environment"
  source: "managed/pi/skills/delivery-classify/SKILL.md"
---

## User Input

```text
$ARGUMENTS
```

Consider any user-specified task IDs or classification overrides before proceeding.

## Preconditions

1. Read the repository `AGENTS.md`, active constitution, `spec.md`, `plan.md`, and `tasks.md`.
2. Confirm `speckit-analyze` is complete. Select only dependency-ready task IDs for the wave.
3. Apply the global policy's authoritative blocker taxonomy, scope decisions, protected
   authorization boundaries, and stable delivery roles throughout.

## Classify

Assign exactly one value on each axis:

**Context axis**
- `greenfield` — no prior source exists for the area being changed
- `brownfield` — modifying, extending, or integrating with existing source

**Scale axis**
- `micro` — a single, bounded change with no cross-file dependencies
- `feature` — coherent capability change across a bounded file surface
- `system` — architectural or cross-cutting change spanning multiple subsystems

**Risk axis**
- `routine` — no production paths, credentials, schema migrations, or published APIs
- `sensitive` — touches authentication, authorization, data models, or shared infrastructure
- `production` — live traffic path, schema migration, or irreversible state change

## Route Assignment

| Classification | Route |
|---|---|
| routine micro (any context) | `lightweight` — lead executes; no subagent dispatch |
| routine feature/system | `mutable-delegation` — implementation-worker dispatch + quality gate |
| sensitive/production (any scale) | `readonly-delegation` — reviewer analysis only; lead implements |

## Brownfield Evidence Gate

For **brownfield feature or system** work, this step is mandatory before route confirmation.

Run codebase-memory-mcp CLI to confirm the graph is indexed and collect evidence. Every call
needs `--project`. A worktree is its own project, and one repository root can have several, so
find the project first and never guess between matches:

```bash
codebase-memory-mcp cli list_projects          # pick the one whose root_path is this checkout
codebase-memory-mcp cli index_status --project "<project>"
codebase-memory-mcp cli search_graph --project "<project>" --query "<feature area>"
codebase-memory-mcp cli get_architecture --project "<project>" --aspects overview
codebase-memory-mcp cli get_architecture --project "<project>" --aspects dependencies
```

`--aspects` takes one aspect per flag (valid: `all`, `overview`, `structure`, `dependencies`,
`routes`, `languages`, `packages`, `entry_points`, `hotspots`, `boundaries`, `layers`,
`file_tree`, `clusters`), so make one call per aspect. If the checkout is not indexed or several
projects match, stop and ask, or run `index_repository` for the checkout. Cite each evidence item
as a `path` or a `symbol` so code can verify it.

The gate is fail-closed: do not confirm `mutable-delegation` or `readonly-delegation`
for brownfield feature/system work unless:
- Index status is `ready`
- At least one concrete evidence item (symbol, path, or dependency edge) is returned
- You have verified graph conclusions with a targeted source read

For **greenfield** work: skip the graph check. Record architecture first; index only after
meaningful source structure exists.

For **micro** work (any context): graph evidence is recommended but not required.

## Completion Report

State:
- Classification: `<context>/<scale>/<risk>`
- Route: `<lightweight|mutable-delegation|readonly-delegation>`
- Selected task IDs (dependency-ready wave only)
- Graph evidence summary (brownfield feature/system only)
- Any scope concern that prevents safe delegation

### Record it in `delivery.md`

Write the result into the feature's `delivery.md` in exactly this form. Code parses it and fails
closed to `readonly-delegation` when a section is missing, duplicated, invalid or inconsistent:

```markdown
## Classification
- Classification: `brownfield/feature/routine`
- Route: `mutable-delegation`
- Selected task IDs: T001, T002
- Graph evidence summary: index ready; `scripts/example.py` and its callers verified

## Task surfaces
- T001: `src/a/`, `src/b.py`
- T002: `tests/`

## Task checks
- T001: `python3 -m unittest discover -s tests`
- T002: `python3 -m unittest tests.test_b`
```

The route must match the classification: routine micro is `lightweight`, routine feature or
system is `mutable-delegation`, and sensitive or production is `readonly-delegation` (which needs
no surfaces or checks). Surfaces are exact files or `dir/` roots (one trailing `/**` is accepted),
with no globs, no `..`, no repository root, and no overlap between tasks in one wave. Checks are
one command per bullet, run without a shell, and never a placeholder.

### Hand-off

The engineer confirms the classification and delivery record. The SSSF workflow
reads only that confirmed record. Use `adw_speckit_build` for routine mutable
work and `adw_speckit_review` for sensitive/production read-only support. The
accountable lead retains sensitive mutation and canonical task-status ownership.
