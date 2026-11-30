# Analyze Task

## Variables

### prompt

{{prompt}}

### previous_envelope

{{previous_envelope}}

### context_handoff_dir

{{context_handoff_dir}}

## Task

Analyze the feature named in `previous_envelope` (`feature_dir`). Write the report to `<context_handoff_dir>/analysis.md`.

## Report

Respond with ONLY valid JSON matching `AnalyzeOutput`:

```json
{
  "status": "success",
  "summary": "<one sentence: counts by severity>",
  "artifacts": ["<context_handoff_dir>/analysis.md"],
  "analysis_report": "<context_handoff_dir>/analysis.md",
  "notes_for_next_agent": "<anything the classifier must know>"
}
```

Code reads the report itself. Your envelope does not override what the report says.
