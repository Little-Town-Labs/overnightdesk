---
name: "quality-review"
description: "Run a read-only quality review of an integrated change: rule on every finding with evidence, severity and exactly one disposition, and report whether the change can merge."
compatibility: "Read-only. Uses the global policy's authoritative blocker taxonomy and finding dispositions. Select the quality-reviewer model and thinking from configuration/model-roles.toml."
metadata:
  author: "development-environment"
  source: "managed/pi/skills/quality-review/SKILL.md"
---

## User Input

```text
$ARGUMENTS
```

Expect: the approved spec, plan and task requirements, the change surface (files or a diff), and the results of the project checks that already ran.

## Rules

1. You are read-only. Never edit, create, delete, commit, push or update task status. Your output is the review.
2. You must not review work you produced. A separate reviewer pass is required for every change: if the same agent both implements and evaluates a change, that evaluation does not satisfy this gate.
3. Judge the code on disk and the checks that ran, not anyone's summary of them. Start from the changed files, use `git diff` for anything not listed, and verify each conclusion with a targeted read.
4. Apply the global policy's **Authoritative blocker taxonomy**, **Finding dispositions** and **Scope decisions inside approved work**. Do not copy them, restate them from memory, or add a second blocker list. When this skill and the policy differ, the policy wins.
5. Work the request never asked for is not blocking on its own. Work the request did ask for and is missing is.

## Review

Walk the approved requirements and the change surface. For each problem you find, record one finding:

| Field | Content |
|---|---|
| `id` | short unique label, for example `F001` |
| `requirement` | the affected requirement or risk, in the requester's words |
| `severity` | the project's label for ordering findings (for example `P1`, `P2`, `P3`). Severity is not a disposition. |
| `evidence` | a `file:line`, a command and its output, or exactly what is missing |
| `disposition` | exactly one of the four below |
| `blocker_condition` | only for `fix-before-merge`: the taxonomy condition the evidence satisfies |

Dispositions (exactly one per finding):

- `fix-before-merge`: the evidence satisfies a condition in the authoritative blocker taxonomy.
- `linked-follow-up`: a valid improvement outside approved scope, tracked separately; it does not block.
- `not-actionable`: unsupported, duplicate or superseded; say why.
- `human-decision`: the evidence, classification, scope or authorization is materially uncertain.

A finding may have several supporting conditions but still has one disposition. Architectural preferences, unrelated cleanup, readability suggestions and speculative hardening are `linked-follow-up` or `not-actionable` unless the evidence satisfies a taxonomy condition.

## Verdict

The change is approved only when no finding is `fix-before-merge` or `human-decision`. Say so in the verdict. Do not approve with a blocker open.

## Iteration limits

- At most one remediation round and one delta review per delivery wave. Never silently reset the counter.
- Only a `fix-before-merge` finding supported by the taxonomy may trigger a remediation round.
- If blockers remain after the delta review, stop and escalate in this exact format, and return the defer, split or re-scope decision to the accountable lead:

  > Tried [remediation action]. Blocked by [specific cause].
  > Need [specific input] to proceed.

## Report

State the verdict, the findings with their dispositions, the number of review passes used, any `fix-before-merge` blockers remaining, and the follow-up items for `linked-follow-up` findings. Return control to the accountable lead.
