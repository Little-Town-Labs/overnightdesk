# Plan Task

## Variables

### prompt

{{prompt}}

### previous_envelope

{{previous_envelope}}

### context_handoff_dir

{{context_handoff_dir}}

## Task

Create the Spec Kit feature for `prompt`. Then confirm `spec.md`, `plan.md` and `tasks.md` exist and are non-empty in the feature directory.

## Report

Respond with ONLY valid JSON matching `PlannerOutput`:

```json
{
  "status": "success",
  "summary": "<one sentence>",
  "artifacts": ["specs/NNN-name/spec.md", "specs/NNN-name/plan.md", "specs/NNN-name/tasks.md"],
  "feature_dir": "specs/NNN-name",
  "commit_message": "<imperative subject for committing the three documents>",
  "notes_for_next_agent": "<what the analyzer must know>"
}
```

`feature_dir` is the directory you actually created. Code checks it against disk and `.specify/feature.json`.
