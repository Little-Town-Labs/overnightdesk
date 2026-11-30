# Classify Task

## Variables

### prompt

{{prompt}}

### previous_envelope

{{previous_envelope}}

### context_handoff_dir

{{context_handoff_dir}}

## Task

Classify the feature in `previous_envelope`'s run and write `<context_handoff_dir>/delivery.proposal.md`:

```
## Classification
- Classification: `<context>/<scale>/<risk>`
- Route: `<lightweight|mutable-delegation|readonly-delegation>`
- Selected task IDs: T001, T002
- Graph evidence summary: <one line>

## Task surfaces
- T001: `src/a/`, `src/b.py`
- T002: `tests/`

## Task checks
- T001: `python3 -m unittest discover -s tests`
- T002: `python3 -m unittest tests.test_b`
```

Task checks are one command per bullet, run without a shell (no `;`, `&&`, `|` or redirects), and never a placeholder or a bare `echo`. A mutable route needs at least one real check for every selected task.

Routes: routine micro is `lightweight`; routine feature or system is `mutable-delegation`; sensitive or production is `readonly-delegation`. Select only dependency-ready tasks.

## Report

Respond with ONLY valid JSON matching `ClassifyOutput`:

```json
{
  "status": "success",
  "summary": "<one sentence>",
  "artifacts": ["<context_handoff_dir>/delivery.proposal.md"],
  "proposal_path": "<context_handoff_dir>/delivery.proposal.md",
  "graph_evidence": [{"kind": "path", "value": "scripts/_environmentctl/planning.py"}],
  "notes_for_next_agent": "<what the engineer should check>"
}
```
