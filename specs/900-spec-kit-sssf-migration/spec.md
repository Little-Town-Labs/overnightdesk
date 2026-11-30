# Spec Kit and SSSF delivery migration

Owner request: migrate this project from Ringer to Spec Kit and SSSF while preserving
existing work and leaving the user's Codex config unchanged.

## Scope and requirements

- FR-001 Keep current core Spec Kit integration, customized templates, active product
  feature pointers, plans, tasks, security constraints and existing source intact.
- FR-002 Remove the Ringer extension, generated commands/skills, hooks, retired delivery
  workflow registrations and current executable Ringer prerequisites. Historical
  adoption records and prior product evidence remain preserved and clearly labeled.
- FR-003 Stamp a project-owned SSSF factory from development-environment reviewed head
  486021c83179735133b86c5a50414101a5f34978 (Issue #61 permission repair based on merged f7805b3), upstream
  de31374882e7a4e3e5b7bb9bd09e69dc2f779356. Keep neutral classification and independent
  review, exact task scope/checks, one remediation/delta, protected approval and sensitive
  lead-only mutation. No workers, models or live fixtures are launched by migration.
- FR-004 Provide executable delivery verification: actual stamp integrity, core integration
  preservation, no retired hooks/workflows, and regression tests for missing/drifted
  factory and restored hooks. Verification must not require an installed Ringer tool.
- FR-005 Preserve Codex configuration byte-for-byte and keep all work isolated. No global
  profile/package mutation, service/database operation, production activation, Git push
  or merge is authorized by this migration.

## Acceptance and non-goals

A fresh project copy verifies with Spec Kit + the stamped SSSF files, without Ringer.
Tampered factory, newly altered core files, or restored Ringer hooks fail verification.
All unrelated source, active feature state and customized templates remain identical.
SSSF plan/build/review/commit commands are documented; actual execution needs reviewed
scope, provider setup and its existing approvals. Product work, schema changes, tool
upgrades, suite-root changes and hosted publication are non-goals.

## Clarification

No critical gaps for the bounded source migration. Existing stricter project rules win;
portfolio migration does not authorize production or provider actions.
