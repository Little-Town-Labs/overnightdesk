# Implementation Task

## Variables

### prompt

{{prompt}}

### previous_envelope

{{previous_envelope}}

### context_handoff_dir

{{context_handoff_dir}}

## Task

Carry out the tasks described in `prompt`, guided by `previous_envelope` when it is present, then emit your Report.

## Report

Respond with ONLY valid JSON matching `BuildOutput`:

```json
{
  "status": "success",
  "summary": "<one sentence describing what you built>",
  "changed_files": ["src/a/example.py"],
  "artifacts": [],
  "commit_message": "<imperative one-line git subject for the code you changed>",
  "notes_for_next_agent": "<how to verify this work>"
}
```

`changed_files` lists every file you changed or created, and nothing else. Code compares it with the worktree.
