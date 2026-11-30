# Quality Review Task

## Variables

### prompt

{{prompt}}

### previous_envelope

{{previous_envelope}}

### context_handoff_dir

{{context_handoff_dir}}

## Task

Review the change described in `previous_envelope` against the approved spec, plan and task requirements.

1. Read the changed files, and `git diff` for anything the envelope did not list.
2. Record one finding per problem, with `id`, `requirement`, `severity`, `evidence` and exactly one `disposition`. Give `blocker_condition` only for `fix-before-merge`.
3. Write the review to `<context_handoff_dir>/review.md`, then emit your Report.

## Report

Respond with ONLY valid JSON matching `QualityReviewOutput`:

```json
{
  "status": "success",
  "approved": false,
  "summary": "<one sentence: verdict and counts by disposition>",
  "artifacts": ["<context_handoff_dir>/review.md"],
  "findings": [
    {
      "id": "F001",
      "requirement": "<the affected requirement or risk>",
      "severity": "P2",
      "evidence": "src/server.ts:42 — handler registered without auth",
      "disposition": "fix-before-merge",
      "blocker_condition": "security-or-privacy-violation"
    }
  ],
  "notes_for_next_agent": "<what must change, or how to verify if approved>"
}
```

`status` is `success` when the review itself completed; it is not the verdict. `blocker_condition` is one of: security-or-privacy-violation, credential-exposure, data-loss, unsafe-destructive-behavior-or-migration, failing-required-verification, approved-scope-violation.
