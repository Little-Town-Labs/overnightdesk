# OvernightDesk — Implementation Roadmap

**Source:** PRD v2.1 (2026-03-21)
**Current Constitution:** v3.0.0; roadmap lineage began at v1.0.0 (2026-03-21)
**Generated:** 2026-03-21; current-delivery checkpoint refreshed 2026-08-01

---

## Executive Summary

OvernightDesk began as a managed Claude Code hosting platform. Production agent
runtimes now use Hermes, with the Next.js application acting as the Better Auth,
membership, billing, dashboard, and orchestration shell. The historical phase
catalog below is retained for lineage; current delivery status is governed by
the active Spec Kit feature artifacts and the production platform standard.

**Historical numbered features:** 61
**Active Spec Kit feature:** Feature 035 — Titus meeting briefs
**Current critical path:** Complete the reviewed organizer-meeting workflow:
seven-day encrypted transcript custody, hard no-tool Hermes analysis, fixed
Gary/Austin draft email, exact approve/hold, deterministic project-note/Kanban
filing, and stream/discard recording verification. Austin availability is not a
gate; the completed Gary meeting is the production canary. Channel meetings and
Graph webhook subscriptions are the next separately gated feature (issue #165).

## Current Delivery Checkpoint — 2026-08-04

- **Feature 035 — deployed and canary-accepted; filing gated:** The MVP
  workflow turns an organizer-scoped Teams transcript into a bounded four-section
  Markdown brief through the existing no-tool/no-memory Hermes path, encrypts raw VTT
  for exactly seven days, and automatically emails a deterministic draft to
  exactly Gary and Austin after outbound SecurityTeam screening. A clean exact
  `APPROVE <reference>` or `HOLD <reference>` reply from either owner is parsed
  deterministically by the existing email poller; approval invokes a private
  least-privilege filer for create-only internal project notes and one Kanban
  task per action/commitment. Unknown projects route to a dedicated
  `meeting-triage` board. Recording MP4 is streamed, hashed, correlated, and
  discarded without media analysis. The feature is brownfield/system and
  sensitive/production: delegated work is read-only, the accountable lead owns all mutation and final
  quality, and deployment is disabled-first. Channel bot installation,
  channel-meeting discovery, and Graph subscription/webhook lifecycle remain a
  separate follow-on.
  Unit, race, vet, build, runtime projection, security-contract, and filer
  qualification gates pass. The final Markdown release is represented by PRs
  185, 186, 190, and 192; PR 193 records the durable closeout. Its disabled-
  first Aegis canary produced one accepted brief and one fixed-recipient email,
  retained one encrypted custody record, and finished with the safe aggregate
  `pending_review=1`, `briefs=1`, `emails=1`, `custody=1`, `errors=0`. Restart
  verification emitted zero duplicate analysis, brief, or email events. The
  brief marker is present; the filing marker is absent and the filer is
  inactive. T057 is complete for the organizer-scoped Markdown MVP; strict
  structured-JSON routing and filing remain deferred to T058+.

- **Feature 034 — complete, deployed, and restart-verified:** SecurityTeam PR 3
  deployed the non-persisting block-mode dependency. OvernightDesk PR 161
  merged at `f7a4f3d`; its disabled-first Aegis deployment migrated retained
  state to v2 with totals `1/1/0/0`, then the root marker activated the existing
  Gary transcript. Safe lifecycle reports one processed, zero blocked, zero
  retryable, and zero retries. Twenty-two custody checks proved matching
  digests, bounded required-section Titus Markdown, protected-value exclusion,
  raw/screened non-retention, root-only files, allowlisted structured logs, and
  a secret-free container environment. A scoped restart emitted zero content
  lifecycle events and retained the processed artifact. Platform-standard PRs
  74–76 are synchronized on Aegis at `5112f11`; both Ops listeners are healthy.
  Raw and screened transcript input receives zero durable retention. Recording
  content, channel meetings, public ingress, subscriptions, general
  project-knowledge writes, and an Austin meeting remain outside this slice.

- **Feature 033 — merged, deployed, active, and restart-verified:** The
  completed Gary pilot proved one transcript and one recording,
  while Austin correctly returned zero artifacts because he did not conduct the
  meeting. Proper organizer-wide delta checks returned HTTP 200 and a final
  cursor for all four organizer/type streams, so both application access
  policies are working. The isolated Go worker now provides exact Phase
  projection, four-stream atomic delta state, metadata-only deduplication, safe
  health/handoff output, bounded retry, no public ingress, and independent
  disable/rollback. Sol review remediation added provider-returned continuation
  compatibility, complete state semantics, retry-exhaustion telemetry,
  deletion-aware source releases, and a cycle-wide retained-state memory
  envelope under the 256 MiB runtime limit. T046 and T047 then made release
  trees root-owned and nonwritable, added content/type/ownership revalidation
  before every build or reuse, and proved each invariant behaviorally against
  temporary release trees and an isolated unsupported-type mutant. Go
  unit/race/vet/build checks, 12 Python security/projection contracts, shell
  checks, and a Docker-format ARM64 Podman image/container inspection pass. PR
  160 merged, the worker was installed disabled and separately activated, all
  four cursors remained healthy across restart, and no Graph content endpoint,
  Hermes handoff, webhook, or subscription was introduced.

## Current Delivery Checkpoint — 2026-07-29

- **Feature 032 — read-only connection active; workspace acceptance pending:**
  Exact runtime commit `06a4297` is deployed on Aegis with
  `linear_state=ready`, 32 read-only tools, and all unrelated Titus
  verification healthy. Live canaries proved the single approved team,
  team/status/project/cycle/issue/detail reads, six unavailable mutation
  dispatches, an unchanged provider snapshot, unapproved-team denial, restart
  persistence, and disabled-to-ready rollback. Ringer approved the one
  production compatibility correction for the provider's `extract_images`
  read tool. T029 remains open because the workspace still has default
  statuses, no projects or current cycle, no hostile-content fixture, and no
  native GitHub link evidence. The release still adds no write path, webhook,
  bridge, database copy, cache, event ledger, semantic copy, GitHub credential,
  or GitHub Issues synchronization.

## Current Delivery Checkpoint — 2026-07-26

- **Feature 029 — implementation authorized:** Live read-only preflight proved
  Walter and Mitchel use separate Titus-independent Codex OAuth credentials and
  that Hermes v0.19.0 supports the required `openai-codex` provider. Titus is
  healthy on OpenRouter, but its current startup projection couples the primary
  model selector to the TencentDB memory LLM. The approved migration therefore
  introduces an explicit MiMo memory selector before changing Titus to
  Sol/medium with bounded Luna/high delegation. No credential copying,
  authority expansion, route, identity, volume, channel, tool, or memory
  backend change is permitted.

## Current Delivery Checkpoint — 2026-07-24

- **Feature 027 — production qualified at 37/40:** Official release intake
  identified Hermes Agent v0.19.0 / v2026.7.20 and exact OCI index
  `sha256:c1731f7...15ea82`; the exact ARM64 base produced derived image ID
  `sha256:258a879...503c`. Copied-volume staging, bounded Sol review, merged
  source synchronization, and sequential Mitchel, Walter, then Titus cutovers
  passed. All three live runtimes report v0.19.0 with config schema 33,
  explicit manual/deny approvals, preserved provider/model routes, exact
  tenant cron/MCP/auth contracts, unchanged named volumes, zero published
  ports, and zero restarts. The future-tenant provisioner uses the exact v0.19
  digest. Public protected routes, Nginx, Ops, aggregate logs, and observation
  passed; v0.18 rollback handles remain retained. No production test message,
  authority change, provider/model change, or volume deletion occurred. The
  playbook now includes every harness and live-projection lesson discovered
  during rollout. Final source, YAML, shell, Spec Kit, bounded Ringer Sol, and
  diff qualification passed. T038-T040 remain for PR publication, exact
  standard synchronization, and clean worktree confirmation.

- **Feature 025 — guarded production path active:** Direct hosted AgentMail
  mutations remain removed. Titus now uses one approval-bound, SecurityTeam-
  screened, idempotent send path with exact provider readback, ordinary-language
  draft composition, and internal-only tool controls. Two provider records that
  initially returned `provider_text_mismatch` were reconciled without retry:
  removing only AgentMail's exact deterministic footer reproduced each
  immutable pre-send draft digest. PR 121 deployed the exact footer verifier
  with 94/94 tests and a Titus-only restart; all unrelated production
  identities were preserved. The T050 rehearsal then projected Titus to the
  exact hosted read-only fallback and preserved the mode-0600 attempt ledger,
  every named volume, route, certificate, intake state, and unrelated
  container. T051 removed only the rollback marker and restored the exact
  guarded tool set. One normal health interval ended with zero relevant Titus,
  SecurityTeam, Nginx, or Ops errors, and no qualification email or retry was
  sent. Standard PR 42 and OvernightDesk PR 123 then merged, and the exact
  OvernightDesk merge reached Ready on all production aliases. Final read-only
  qualification proved guarded sending active with the rollback marker absent,
  the exact eight hosted reads and two guarded tools healthy, and zero recent
  critical signatures. Feature 025 is complete at 78/78 and authorized Feature
  024 to resume.

- **Feature 024 — complete at 57/57:** Titus's
  native Hermes dashboard is active at
  `titus-dashboard.overnightdesk.com` behind exact canonical membership,
  runtime-scoped self-hosted OIDC, and the same selected-agent capability path
  used by Overview, Chat, Settings, and Admin. Controlled authority denials,
  logout/expiry/revocation, restart persistence, active rollback/restoration,
  Titus-only Kanban owner acceptance, and the observation window passed on
  2026-07-24 without cross-agent state loss. The first Sol review identified
  five Required authority and lifecycle findings; test-first remediation now
  rejects timestamp suspension/revocation at the platform boundary, supports
  canonical non-owner members, revalidates the exact active platform/hostname/
  OIDC context, executes OIDC-first rollback, and bounds audit actors. Complete
  regression qualification passed 108 Jest suites/1,190 tests, 94 Titus tests,
  the production build, 26 Chromium scenarios, the high-severity audit gate,
  shell/credential/diff checks, and disposable Neon lifecycle coverage. The
  bounded Sol delta approved all five corrections with no new Critical issue.
  Platform-standard PR 43 merged at `2dc8b02` and its exact
  production-mounted checkout is healthy. OvernightDesk PR 125 merged at
  `42081f0`; its exact Vercel production deployment reached Ready, the exact
  Titus source synchronized to Aegis without a runtime restart, and final
  active membership/OIDC, route, source-hash, container, error-sentinel, and
  public-boundary checks passed. Feature 024 is complete.

- **Feature 020 — deployed baseline:** Titus Open WebUI is the accepted
  reference canary. Dashboard PRs 83 and 84 deployed the membership-filtered
  selector, variable agent identity, selected-agent Open Chat and Advanced
  Dashboard actions, and removal of Open Chat from permanent navigation.
- **Feature 022 — complete and owner accepted:** PR 85 deployed the shared selected-agent
  surfaces; PRs 87 and 88 deployed typed provisioner adoption at `29e750e`.
  Overview, Settings, and Admin now share one selected-agent context,
  Runtime structure is consistent for Titus and Walter, ambiguous first-instance
  decisions are removed from migrated surfaces, and arbitrary secret-map input
  is retired in favor of a cataloged, exact-boundary, value-free contract.
- **Production boundary:** the unified presentation, boundary-aware
  provisioner, and typed frontend adapter are live. Only the qualified Titus
  runtime/OpenRouter tuple is write-only; Walter remains read-only. On
  2026-07-22 the owner accepted the authenticated Overview, Settings, Admin,
  Open Chat, and Titus/Walter Runtime experience.
- **Completed release work:** T040-T049 are complete. Engine PR 4 and frontend
  PRs 87/88 passed their review, qualification, publication, rollback, and
  post-deployment health gates; every production result is in `deploys.log`.
- **Completed gate:** T050 authenticated owner acceptance passed; Feature 022
  is closed.
- **Feature 023 — complete at 44/44:** The shared
  capability-driven workspace keeps selected-agent chat available while opening
  the exact native Hermes dashboard independently. Walter's distinct Open WebUI
  container, volume, hostname, Phase boundary, OIDC client, TLS route, canonical
  bindings, rollback path, and primary Codex OAuth provider remain isolated from
  Titus. T022-T025 activation, authority denial/restoration, persistence,
  session lifecycle, cross-surface health, rollback, and initial dashboard
  launch gates passed. PRs 95-97 deployed the chat-dominant persona-aware
  workspace and shared authorization repair. PR 127 repaired the isolated
  persona grants, PR 128 added database-backed native-dashboard session
  revalidation, and PR 129 at `99edf7d` atomically reconciled Walter's exact
  active platform-instance and runtime-scoped OIDC bindings. Its exact Vercel
  deployment reached Ready, production binding verification passed without a
  service restart, and the owner accepted Walter's name/logo, Arena absence,
  Chat, and Advanced Dashboard experience on 2026-07-24. Platform-standard PR
  44 merged at `38e48fb`, synchronized to its actual production-mounted
  checkout, and passed complete mount parity, both Ops health listeners, clean
  logs, and scoped container-preservation checks. Platform-standard PR 45 then
  published that exact synchronization at `90b46c1`. OvernightDesk PR 130
  merged at `bf4bad1`; Vercel independently reported that exact Git SHA Ready
  in production, the public 200/307/401 boundaries passed, both Ops listeners
  returned HTTP 200, relevant Ops/Nginx errors were zero, and scoped tenant
  containers remained running with restart count zero. T031 and Feature 023
  are complete.

---

## What Already Exists

| Component | Repo | Status |
|-----------|------|--------|
| Landing page + waitlist | overnightdesk | Shipped |
| Waitlist API + Neon schema | overnightdesk | Shipped |
| Go daemon (engine) | overnightdesk-engine | Complete, 81.2% coverage |
| Security pipeline schema (6 migrations) | overnightdesk-securityteam | Schema complete |

---

## Feature Inventory

### Feature 1: Platform Database Schema
**Source:** PRD Section 6 (Data Model)
**Description:** Extend Neon schema with users, subscriptions, instances, fleet_events, usage_metrics, and platform_audit_log tables using Drizzle ORM migrations.
**Complexity:** Small
**Priority:** P0 (Critical)
**Notes:** Foundation for everything. Waitlist table already exists. Security team tables already exist in separate migrations.

### Feature 2: User Authentication
**Source:** PRD Section 5, Phase 1
**Description:** Email + password registration, email verification, sign in/out, password reset, session management (cookie-based via Better Auth), protected routes, waitlist-to-account conversion.
**Complexity:** Medium
**Priority:** P0 (Critical)
**Notes:** Better Auth on existing Neon database. Waitlist emails get priority conversion.

### Feature 3: Transactional Email
**Source:** PRD Section 5, Phase 8
**Description:** Resend integration for email verification, password reset, welcome email, payment notifications, provisioning confirmation, auth reminders. CAN-SPAM compliant unsubscribe.
**Complexity:** Small
**Priority:** P0 (Critical)
**Notes:** Pulled forward — auth needs email verification, payment needs failure notifications. These are not optional polish; they are required by the auth and billing flows.

### Feature 4: Stripe Payments
**Source:** PRD Section 5, Phase 2
**Description:** Pricing page with plan tiers, Stripe Checkout (redirect flow), webhook handler for subscription lifecycle events, Stripe Customer Portal link, grace period (3 days) for failed payments, subscription status in NeonDB, gate dashboard behind active subscription.
**Complexity:** Large
**Priority:** P0 (Critical)
**Notes:** Webhook events: checkout.session.completed, invoice.paid, invoice.payment_failed, customer.subscription.updated, customer.subscription.deleted. Must be idempotent.

### Feature 5: Provisioning Pipeline
**Source:** PRD Section 5, Phase 5
**Description:** Stripe webhook triggers provisioning request to Oracle Cloud provisioner service. Container creation with full security hardening. Per-tenant subdomain ({tenant}.overnightdesk.com). Nginx server block generation. Network isolation. Bearer token generation. Status tracking (queued → provisioning → awaiting_auth → running → error). Health check polling. Deprovisioning on cancellation (30-day data retention). Welcome email with dashboard URL and bearer token.
**Complexity:** Extra Large
**Priority:** P0 (Critical)
**Notes:** This is the most complex feature. Spans Vercel (orchestration) + Oracle Cloud (execution). Provisioner service may live in this repo or a dedicated infra directory.

### Feature 6: Claude Code Onboarding
**Source:** PRD Section 5, Phase 4
**Description:** xterm.js terminal component in dashboard. Guided onboarding UI (Step 1: Click Connect → Step 2: Log in → Step 3: Done). Auth status display (connected/expired/not configured) polling /api/auth-status. Re-auth flow for expired tokens. Clear messaging about credential ownership.
**Complexity:** Medium
**Priority:** P0 (Critical)
**Notes:** Engine backend complete (WebSocket PTY, ticket auth, auth-status endpoint). This is frontend-only work, but it is the moment the product becomes real for the customer.

### Feature 7: Customer Dashboard
**Source:** PRD Section 5, Phase 6
**Description:** Dashboard home showing instance status. Claude Code auth status. Heartbeat configuration (enable/disable, interval, prompt, quiet hours). Job management (create/view/delete cron jobs). Activity log (recent Claude runs). Subscription status summary. Account settings (email, password change, delete account). Instance restart control.
**Complexity:** Large
**Priority:** P1 (High)
**Notes:** Consumes engine REST API for tenant-specific data. Platform API for billing/account data.

### Feature 8: Messaging Bridge Setup
**Source:** PRD Section 5, Phase 7
**Description:** Telegram setup wizard (BotFather instructions, token input, user ID input). Discord setup wizard (Developer Portal instructions, token input, user ID input). Bridge status display (connected/disconnected, last message). Calls engine API: PUT/GET /api/telegram, PUT/GET /api/discord.
**Complexity:** Small
**Priority:** P1 (High)
**Notes:** Engine backend complete. This is wizard UI + API calls. Bot tokens stored in engine DB, never exposed in GET responses.

### Feature 9: Fleet Monitoring Integration
**Source:** PRD Section 3 (Architecture), Section 8 (Non-Functional)
**Description:** Agent Zero integration for fleet health monitoring. Health check polling (30m interval). Dead-man's switch (6h host-level cron). Fleet event ingestion into platform database. Owner notifications via Telegram for incidents. Dashboard display of fleet health.
**Complexity:** Medium
**Priority:** P2 (Medium)
**Notes:** Agent Zero runs on OpenRouter (platform key). This connects the monitoring layer to the platform database and dashboard.

### Feature 10: Usage Metrics & Reporting
**Source:** PRD Section 6 (usage_metrics table), Section 10 (Success Metrics)
**Description:** Collect usage data from tenant instances (claude_calls, tool_executions per day). Dashboard display of usage trends. Platform-level metrics for business decisions (conversion rates, churn, provisioning success rate).
**Complexity:** Small
**Priority:** P2 (Medium)
**Notes:** Table already defined in schema. Engine exposes job/conversation data via API. This aggregates it for the platform view.

---

## Dependency Graph

```
Feature 1 (Schema) → Blocks: 2, 4, 5, 7, 9, 10
Feature 2 (Auth) → Blocks: 4, 7, 8
Feature 3 (Email) → Blocks: nothing (consumed by 2, 4, 5)
Feature 4 (Stripe) → Blocks: 5, 7
Feature 5 (Provisioning) → Blocks: 6, 7, 8, 9
Feature 6 (Onboarding) → Blocks: 7 (full dashboard needs auth status)
Feature 7 (Dashboard) → Blocks: 8
Feature 8 (Bridges) → Independent after 7
Feature 9 (Fleet) → Independent after 5
Feature 10 (Metrics) → Independent after 5
```

**Critical Path:** Schema → Auth + Email → Stripe → Provisioning → Onboarding → Dashboard

---

## Implementation Phases

### Phase 1: Foundation
**Goal:** Users can create accounts and sign in. Email infrastructure works.

**Features:**
- Feature 1: Platform Database Schema (P0, Small)
- Feature 2: User Authentication (P0, Medium)
- Feature 3: Transactional Email (P0, Small)

**Dependencies:** None
**Parallel Work:** Feature 3 can be built alongside Feature 2 — email verification needs both to integrate, but they can be developed concurrently and wired together.

**Phase 1 Completion Gate:**
- [ ] Users can register, verify email, sign in, sign out, reset password
- [ ] Protected routes redirect to login
- [ ] Waitlist emails can convert to accounts
- [ ] Email verification and password reset emails send via Resend
- [ ] All platform tables exist and migrate cleanly

---

### Phase 2: Billing
**Goal:** Authenticated users can subscribe and pay.

**Features:**
- Feature 4: Stripe Payments (P0, Large)

**Dependencies:** Phase 1 complete (auth required)

**Phase 2 Completion Gate:**
- [ ] Pricing page displays plans
- [ ] Stripe Checkout creates subscription
- [ ] Webhooks handle full lifecycle (paid, failed, updated, canceled)
- [ ] Failed payment notification emails send
- [ ] Dashboard/provisioning gated behind active subscription
- [ ] Stripe Customer Portal accessible for self-service

---

### Phase 3: Infrastructure
**Goal:** Paying users get a running container automatically.

**Features:**
- Feature 5: Provisioning Pipeline (P0, Extra Large)
- Feature 6: Claude Code Onboarding (P0, Medium)

**Dependencies:** Phase 2 complete (Stripe triggers provisioning)
**Parallel Work:** Feature 6 frontend can be built in parallel with Feature 5 provisioner backend — they integrate when a container exists to connect to.

**Phase 3 Completion Gate:**
- [ ] Stripe checkout.session.completed triggers container provisioning
- [ ] Container created with full security hardening (seccomp, AppArmor, read-only rootfs)
- [ ] Per-tenant subdomain routed via nginx
- [ ] Bearer token generated and sent in welcome email
- [ ] Customer can open xterm.js terminal and authenticate Claude Code via OAuth
- [ ] Dashboard shows auth status (connected/expired/not configured)
- [ ] Subscription cancellation schedules deprovisioning
- [ ] Provisioning status visible to customer (queued → provisioning → awaiting_auth → running)

---

### Phase 4: Product
**Goal:** Customers can manage their AI assistant through the dashboard.

**Features:**
- Feature 7: Customer Dashboard (P1, Large)
- Feature 8: Messaging Bridge Setup (P1, Small)

**Dependencies:** Phase 3 complete (need running instance to manage)
**Parallel Work:** Feature 8 is a subset of the dashboard but can be built as a standalone page/component in parallel.

**Phase 4 Completion Gate:**
- [ ] Dashboard shows instance status, activity log, subscription summary
- [ ] Heartbeat configuration works (enable/disable, interval, prompt, quiet hours)
- [ ] Job management works (create/view/delete cron jobs)
- [ ] Telegram setup wizard configures bridge via engine API
- [ ] Discord setup wizard configures bridge via engine API
- [ ] Bridge status displays correctly
- [ ] Account settings (email change, password change, delete account)

---

### Phase 5: Operations
**Goal:** Platform has monitoring and usage visibility.

**Features:**
- Feature 9: Fleet Monitoring Integration (P2, Medium)
- Feature 10: Usage Metrics & Reporting (P2, Small)

**Dependencies:** Phase 3 complete (need running instances to monitor)
**Can Start Early:** These can begin development after Phase 3, running in parallel with Phase 4.

**Phase 5 Completion Gate:**
- [ ] Agent Zero health checks feed into platform database
- [ ] Dead-man's switch cron active at host level
- [ ] Owner receives Telegram alerts for fleet incidents
- [ ] Usage metrics collected daily per tenant
- [ ] Dashboard shows usage trends (if dashboard exists from Phase 4)

---

## Risk Assessment

### Feature 2: User Authentication
**Technical:** Better Auth integration with existing Neon database — medium risk, well-documented library.
**Mitigation:** Follow Better Auth docs precisely. Test waitlist conversion edge cases.

### Feature 4: Stripe Payments
**Technical:** Webhook reliability and idempotency — medium risk.
**Business:** Payment failures directly impact revenue — high risk.
**Mitigation:** Idempotent webhook handlers (check event ID before processing). Grace period for failed payments. Stripe test mode for all development.

### Feature 5: Provisioning Pipeline
**Technical:** Cross-system orchestration (Vercel → Oracle Cloud) — high risk. Network configuration, DNS propagation, container security — many moving parts.
**Mitigation:** Start with manual provisioning script, automate incrementally. Test security hardening thoroughly before any customer container runs. Feature 5 is the riskiest feature in the roadmap — allocate extra time.

### Feature 6: Claude Code Onboarding
**Technical:** WebSocket proxy through nginx to container PTY — medium risk. OAuth flow opens in new tab, terminal must detect completion.
**Mitigation:** Engine already handles this (ticket auth, scoped PTY). Frontend polls /api/auth-status for completion. Test across browsers.

---

## Constitutional Compliance

### Principle 1: Data Sacred
- [x] No features access tenant data directly — all go through engine API
- [x] Claude Code credentials never touch platform frontend
- [x] Platform database stores only operational metadata

### Principle 2: Security
- [x] Auth feature includes rate limiting, CSRF, secure cookies
- [x] Stripe webhooks verify signatures
- [x] All API routes check authentication
- [x] Provisioning applies full container hardening

### Principle 4: Simple Over Clever
- [x] Stack limited to approved technologies (Next.js, Drizzle, Better Auth, Stripe, Resend)
- [x] No state management libraries, no GraphQL, no real-time frameworks
- [x] Single Next.js app, no microservice decomposition

### Principle 5: Business Pays for Itself
- [x] All services start on free tiers
- [x] Upgrade triggers documented in constitution

### Principle 8: Platform Quality Drives Retention
- [x] Onboarding flow designed for non-technical users
- [x] Error states required for every user-facing flow
- [x] Mobile-responsive dashboard required
- [x] Status indicators must reflect real-time truth

### Test-First Imperative
- [x] Every feature will follow TDD (RED → GREEN → IMPROVE)
- [x] 80%+ coverage required
- [x] E2E tests for critical flows (signup, payment, dashboard)

---

## Execution Checklist

### Pre-Implementation
- [x] PRD reviewed (v2.1)
- [x] Constitution established (v1.0.0)
- [x] Features identified and numbered (10)
- [x] Dependencies mapped
- [x] Priorities assigned
- [x] Phases defined (5)
- [x] Risks assessed

### Phase 1: Foundation — COMPLETE (2026-03-21)
- [x] `/speckit-specify 1-platform-schema` — committed 35dc58d
- [x] `/speckit-specify 2-user-authentication` — committed 3d141e0
- [x] `/speckit-specify 3-transactional-email` — committed 9183817
- [x] Implement all Phase 1 features
- [x] **Gate:** Users can register, verify, sign in, reset password

### Phase 2: Billing — COMPLETE (2026-03-22)
- [x] `/speckit-specify 4-stripe-payments` — committed 70dfb54
- [x] Implement Feature 4
- [x] **Gate:** Users can subscribe, pay, manage billing

### Phase 3: Infrastructure — COMPLETE (2026-03-22, Vercel side)
- [x] `/speckit-specify 5-provisioning-pipeline` — committed e91bf04 (Vercel side)
- [x] `/speckit-specify 6-claude-code-onboarding` — committed 5e12925
- [x] Implement Features 5 and 6 (Vercel side)
- [ ] **Gate:** Payment → container → Claude auth works end-to-end
- [ ] **Remaining:** Oracle Cloud provisioner shell scripts (adapted from ironclaw-saas)

### Phase 4: Product — COMPLETE (2026-03-22)
- [x] `/speckit-specify 7-customer-dashboard` — 409 tests, 20 suites
- [x] `/speckit-specify 8-messaging-bridge-setup` — included in test count
- [x] Implement Features 7 and 8
- [x] **Gate:** Dashboard with heartbeat, jobs, activity, logs, bridges, settings, restart

### Phase 5: Operations — COMPLETE (2026-03-22)
- [x] `/speckit-specify 9-fleet-monitoring` — health checks, owner Telegram alerts, admin fleet dashboard
- [x] `/speckit-specify 10-usage-metrics` — daily collection, customer usage, admin business metrics
- [x] Implement Features 9 and 10
- [x] **Gate:** Vercel Cron health checks (30min) + usage collection (daily), admin dashboards, Telegram notifications

---

### Phase 6: Hardening — COMPLETE (2026-03-22)
**Goal:** Fix integration bugs, add contract tests, prepare for invite-only launch.

**Features:**
- Feature 11: Invite-Only Launch Hardening (P0, Medium) — COMPLETE (`10ebadf`)
- Feature 12: Platform↔Engine Contract Tests & Integration Fixes (P0, Medium) — COMPLETE (`f65a59d`, engine `f8bbac2`)

**Feature 11 delivered:** Middleware whitelist fix, timing-safe provisioner auth, security headers, invite-only registration gate, landing page copy fix, engine-client envelope unwrapping.

**Feature 12 delivered:** Fixed 7 integration bugs (WebSocket URL, heartbeat camel↔snake mapping, Message JSON tags, job timestamps, status nested fields, bridge reconfig detection). Added 28 contract tests validating all 16 engine-client functions against real engine response shapes. Created engine-contracts.ts as single source of truth for wire format.

**Phase 6 Completion Gate:**
- [x] Feature 11: Invite-only launch hardening (501 tests, build clean)
- [x] Feature 12: All 7 integration bugs fixed
- [x] Feature 12: Contract test suite covering all engine response shapes (28 tests)
- [x] Feature 12: Engine Message struct JSON tags (engine repo)

---

### Phase 7: Security Pipeline Integration
**Goal:** Wire SecurityTeam into the platform for email security, outbound checking, and reporting.

**Architecture Decisions (confirmed 2026-03-23):**
- SecurityTeam runs as standalone process on Oracle VM (same host as engine containers)
- Engine↔SecurityTeam communication via HTTP sidecar API on localhost
- Platform reads security tables in shared Neon DB for reporting
- Customer add-on model: Pro plan ($59) includes security, Starter ($29) does not

**Features:**

#### Feature 13: SecurityTeam Standalone Service (P0, Medium)
**Repos:** `overnightdesk-securityteam`
**Description:** Get SecurityTeam running as a standalone HTTP service on Oracle VM. Fix missing migration 006, add `.env.example`, export all modules, wrap pipeline in HTTP API endpoints (`POST /check-outbound`, `POST /scan-inbound`, `GET /status`). Wire email fetcher to support/sales IMAP mailboxes. Deploy Telegram approval bot.
**Dependencies:** Oracle VM access

#### Feature 14: Engine↔SecurityTeam Integration (P0, Medium)
**Repos:** `overnightdesk-engine`, `overnightdesk-securityteam`
**Description:** Engine calls SecurityTeam HTTP API for outbound email/action checks before sending. Engine reads `ingested_messages` table for approved inbound content that Agent Zero should act on. Add `SECURITY_SERVICE_URL` config to engine.
**Dependencies:** Feature 13

#### Feature 15: Platform Security Dashboard (P1, Medium)
**Repos:** `overnightdesk`
**Description:** New Security tab in admin dashboard showing pipeline activity (items processed, flagged, approved, rejected), approval queue status, audit results. API routes reading from `security_approval_queue`, `security_governor_log`, `security_audit_results` tables. Manual "Scan now" trigger button. Telegram/Discord notification integration for security findings (separate channel from existing owner fleet alerts).
**Dependencies:** Feature 13 (tables must be populated)

#### Feature 16: Customer Security Add-On (P2, Large)
**Repos:** `overnightdesk-securityteam`, `overnightdesk-engine`, `overnightdesk`
**Description:** Multi-tenant security pipeline. Add `tenant_id` to all security tables. Per-tenant security pipeline configuration. Each customer's engine calls the security sidecar before outbound actions. Plan tier gating — Pro plan includes security, Starter does not. Dashboard security tab visible to customers on Pro plan.
**Dependencies:** Features 13-15

**Phase 7 Completion Gate:**
- [x] Feature 13: SecurityTeam HTTP service running on Oracle VM (port 4700, healthy 3+ days)
- [x] Feature 13: All 6 migrations deployed (including audit_results)
- [x] Feature 13: HTTP endpoints live (/scan-inbound, /check-outbound, /queue/*, /trigger-scan, /status)
- [x] Feature 14: Engine calls SecurityTeam for outbound checks (SECURITY_URL wired, flagging active)
- [x] Feature 14: Agent Zero reads approved inbound messages (security message poller running)
- [x] Feature 15: Security tab in dashboard (`/dashboard/security` with approval queue + audit panel)
- [x] Feature 15: Manual scan trigger working (API proxy route deployed)
- [ ] Feature 16: Multi-tenant security tables (tenant_id not yet added)
- [ ] Feature 16: Pro plan security gating (not started)

**Phase 7 Status:** 3 of 4 features deployed. Feature 16 (multi-tenant + plan gating) outstanding — P2 priority.

---

### Phase 8: Multi-Agent Evolution
**Goal:** Transform OvernightDesk from single-agent job execution to multi-agent orchestration platform. Inspired by Paperclip's architecture but built our way — in Go, with our container isolation model.

**Vision:** A customer's container runs Agent Zero as the manager agent, with specialist agents created as needed. Issues replace flat jobs. Projects group work. Cost governance prevents runaway spending. The dashboard evolves from "status panel" to "business operations center."

**Architectural Approach:**
- Build back-to-front: engine data model → engine API → dashboard proxy → dashboard UI
- Agent model lives in Go engine (SQLite), not platform DB
- Dashboard proxies to engine API (same pattern as today)
- Agent Zero pre-seeded on first container boot
- Serial queue evolves to per-agent serial execution (N agents, each serial)
- Bridges (Telegram/Discord) route messages to Agent Zero, who delegates

**Features:**

#### Feature 17: Agent Data Model (P0, Medium)
**Repos:** `overnightdesk-engine`
**Description:** Introduce agents as first-class entities in the engine. Agents table with identity (name, role, status, icon), configuration (adapter config, runtime config, heartbeat policy), budget (monthly limit, spent), and hierarchy (reportsTo). Agent Zero pre-seeded on first boot. Agent runtime state table for session persistence. Agent wakeup request table for idempotent execution triggers.
**Complexity:** Medium
**Dependencies:** None (engine-only, additive)
**Data Model:**
- `agents` — id, name, role, status (idle/running/paused/error), adapter_type, runtime_config (JSON), budget_monthly_cents, spent_monthly_cents, reports_to (self-ref), heartbeat_interval_seconds, last_heartbeat_at, created_at, updated_at
- `agent_runtime_state` — agent_id (FK), session_id, state_json, updated_at
- `agent_wakeup_requests` — id, agent_id (FK), source, issue_id (nullable), idempotency_key, status, created_at

#### Feature 18: Issue Lifecycle (P0, Large)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Evolve flat `agent_jobs` into a full issue lifecycle. Issues have status workflow (backlog → todo → in_progress → in_review → done → failed), priority, assignee (agent), project association, and source tracking. Issue comments for collaboration. Existing job creation endpoints produce issues. Bridges create issues assigned to Agent Zero. Heartbeat creates issues per the assigned agent's prompt.
**Complexity:** Large
**Dependencies:** Feature 17 (agents must exist)
**Data Model:**
- `issues` — id, identifier (e.g. "OD-42"), title, description, status, priority, assignee_agent_id (FK), project_id (nullable FK), source, prompt, result, started_at, completed_at, created_at, updated_at
- `issue_comments` — id, issue_id (FK), author_agent_id (nullable FK), author_source, content, created_at
- `issue_counter` — singleton row tracking next issue number
- Migrate existing `agent_jobs` data → `issues` on schema upgrade

#### Feature 19: Execution Runs (P0, Medium)
**Repos:** `overnightdesk-engine`
**Description:** Replace the flat job status with structured execution runs. Each time an agent works on an issue, a run is created with full lifecycle tracking (queued → running → succeeded/failed/timed_out). Runs capture token usage, duration, exit code, session state. Per-agent serial queue (each agent processes one run at a time, multiple agents can run in parallel). Run events table for structured logging.
**Complexity:** Medium
**Dependencies:** Feature 17, Feature 18
**Data Model:**
- `runs` — id, agent_id (FK), issue_id (FK), status, source, exit_code, input_tokens, output_tokens, cost_cents, session_id_before, session_id_after, started_at, finished_at, created_at
- `run_events` — id, run_id (FK), event_type, payload (JSON), created_at
- Replace serial queue with agent-aware queue manager

#### Feature 20: Projects (P1, Small)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Group issues by project. Projects have name, description, color, status, and optional target date. Issues can be assigned to a project. Dashboard shows project list and project-scoped issue views.
**Complexity:** Small
**Dependencies:** Feature 18 (issues must exist)
**Data Model:**
- `projects` — id, name, description, color, status (active/completed/archived), target_date, created_at, updated_at

#### Feature 21: Cost Governance (P1, Medium)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Track per-run token costs. Aggregate by agent and project. Budget enforcement — pause agent when monthly budget exceeded. Cost analytics API for dashboard consumption. Budget policies (warn at 80%, pause at 100%).
**Complexity:** Medium
**Dependencies:** Feature 19 (runs must track tokens)
**Data Model:**
- `budget_policies` — id, agent_id (nullable FK), project_id (nullable FK), monthly_limit_cents, warn_threshold_pct, action (warn/pause), created_at
- `budget_incidents` — id, policy_id (FK), type (warning/breach), spent_cents, limit_cents, created_at
- Cost aggregation queries over `runs` table

#### Feature 22: Routines (P1, Medium)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Evolve file-based cron jobs and heartbeat into DB-backed routines. Routines are scheduled tasks tied to a specific agent with cron expressions, webhook triggers, or interval-based timing. Concurrency policies (skip if running, queue, coalesce). Replaces both heartbeat_state and cron engine with unified routine system.
**Complexity:** Medium
**Dependencies:** Feature 17, Feature 19
**Data Model:**
- `routines` — id, agent_id (FK), name, description, enabled, trigger_type (cron/interval/webhook), trigger_config (JSON), concurrency_policy, last_run_at, next_run_at, created_at, updated_at

#### Feature 23: Approval Workflows (P2, Medium)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Generalize the security approval queue into a structured approval workflow. Agents can request approval for sensitive actions. Approvals have status (pending/approved/rejected/revision_requested), comments, and association to issues. Dashboard shows approval queue. Integrates with existing SecurityTeam screening.
**Complexity:** Medium
**Dependencies:** Feature 17, Feature 18
**Data Model:**
- `approvals` — id, agent_id (FK), issue_id (nullable FK), type, status, payload (JSON), decided_at, created_at
- `approval_comments` — id, approval_id (FK), author_source, content, created_at

#### Feature 24: Skills Management (P2, Small)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Move agent skills from filesystem to database-backed management. Skills are markdown knowledge documents injected into agent context. CRUD API for skills. Dashboard skills editor. Agents can have skills assigned. Retains filesystem skills as read-only defaults.
**Complexity:** Small
**Dependencies:** Feature 17
**Data Model:**
- `skills` — id, name, slug, description, content (markdown), source (system/user/scanned), agent_id (nullable FK — null means all agents), created_at, updated_at

#### Feature 25: Activity & Audit Log (P2, Small)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Structured activity log in the engine tracking all state changes: issue created/updated, agent status changed, run started/completed, approval decided, routine triggered. Dashboard activity page with filtering by entity type.
**Complexity:** Small
**Dependencies:** Features 17-19 (needs entities to log about)
**Data Model:**
- `activity_log` — id, entity_type, entity_id, action, actor_type (agent/system/user), actor_id, changes (JSON), created_at

#### Feature 26: Dashboard Agent Management UI (P1, Large)
**Repos:** `overnightdesk`
**Description:** New dashboard pages for the multi-agent model. Agent list with status indicators and live run counts. Agent detail page with configuration, run history, and session info. Issue list with status workflow filters replacing the flat jobs page. Issue detail with comments and activity. Project list and detail. Cost analytics page. Routines management replacing heartbeat config. Approval queue. Activity log page. Updated dashboard overview with charts and metrics.
**Complexity:** Large
**Dependencies:** Features 17-25 (engine API must exist)
**Notes:** This is the frontend for everything built in Features 17-25. Can be built incrementally as each engine feature lands.

**Phase 8 Dependency Graph:**
```
Feature 17 (Agents) → Blocks: 18, 19, 22, 23, 24, 25, 26
Feature 18 (Issues) → Blocks: 19, 20, 23, 25, 26
Feature 19 (Runs)   → Blocks: 21, 25, 26
Feature 20 (Projects) → Blocks: 26
Feature 21 (Costs)  → Blocks: 26
Feature 22 (Routines) → Blocks: 26
Feature 23 (Approvals) → Blocks: 26
Feature 24 (Skills) → Blocks: 26
Feature 25 (Activity) → Blocks: 26
Feature 26 (Dashboard) → Terminal node
```

**Critical Path:** Agents → Issues → Runs → Costs → Dashboard

**Phase 8 Completion Gate:**
- [x] Feature 17: Agents exist as first-class entities, Agent Zero pre-seeded
- [x] Feature 18: Issues replace flat jobs, full status workflow, comments
- [x] Feature 19: Per-agent execution runs with token tracking, parallel agent execution
- [x] Feature 20: Projects group issues
- [x] Feature 21: Per-agent/project budgets with enforcement
- [x] Feature 22: Routines replace heartbeat + cron with unified scheduling
- [x] Feature 23: Approval queue for agent-requested actions
- [x] Feature 24: DB-backed skills management
- [x] Feature 25: Structured activity log
- [x] Feature 26: Full dashboard UI for multi-agent management
- [x] Existing bridges (Telegram/Discord) route to Agent Zero via issue creation
- [x] All features have 80%+ test coverage
- [x] Engine contract tests updated for new API surface

---

## Phase 9: Platform Hardening & Agent Intelligence

**Source:** Paperclip (paperclip.ing) feature gap analysis, 2026-03-30
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Dependencies:** Phase 8 complete

This phase closes the feature gap with the open-source state of the art (Paperclip, 35.5k stars) while maintaining OvernightDesk's managed hosting + SecurityTeam differentiation. Multi-adapter support excluded — OvernightDesk is Claude Code only by design.

### Small Features (engine-only, 1-2 hours each)

#### Feature 27: Issue Checkout/Release (P0, Small)
**Repos:** `overnightdesk-engine`
**Description:** Atomic issue claim via `POST /api/issues/:id/checkout` that sets assignee + transitions to `in_progress` in a single transaction. Returns 409 Conflict if already checked out. `POST /api/issues/:id/release` returns issue to `todo`. Prevents two agents working the same task.
**Data Model:**
- `issues` — add `checkout_run_id` column (nullable FK to runs)

#### Feature 28: Agent Config Revisions (P1, Small)
**Repos:** `overnightdesk-engine`
**Description:** Track every agent configuration change with before/after snapshots. `GET /api/agents/:id/config-revisions` lists history. `POST /api/agents/:id/config-revisions/:revisionId/rollback` restores a previous config. Safety net for destructive config changes.
**Data Model:**
- `agent_config_revisions` — id, agent_id, source (patch/rollback), changed_keys (JSON), before_config (JSON), after_config (JSON), created_at

#### Feature 29: Billing Codes (P2, Small)
**Repos:** `overnightdesk-engine`
**Description:** Optional `billing_code` field on issues that propagates to runs and cost tracking. Enables cost allocation by business function (e.g., "marketing", "devops", "research").
**Data Model:**
- `issues` — add `billing_code` column (nullable TEXT)
- Cost queries group by billing_code when present

#### Feature 30: Issue Labels (P2, Small)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Color-coded labels for issue classification. CRUD API for labels, M:N join table. Dashboard shows label pills on issue list.
**Data Model:**
- `labels` — id, name, color, created_at
- `issue_labels` — issue_id, label_id (composite PK)

#### Feature 31: Wakeup Coalescing (P1, Small)
**Repos:** `overnightdesk-engine`
**Description:** Deduplicate agent wakeup requests using idempotency keys. If a wakeup with the same key is already pending, increment a coalesced_count instead of creating a duplicate. Prevents thundering herd on rapid events.
**Data Model:**
- `agent_wakeup_requests` — add `idempotency_key` (nullable UNIQUE), `coalesced_count` (default 0)

#### Feature 32: Routine Catch-up Policies (P2, Small)
**Repos:** `overnightdesk-engine`
**Description:** When a routine misses scheduled runs (engine downtime, quiet hours), determine behavior: `skip_missed` (default, current behavior) or `enqueue_missed_with_cap` (enqueue up to N missed runs, default 5). Prevents silent missed work.
**Data Model:**
- `routines` — add `catch_up_policy` (TEXT, default 'skip_missed'), `catch_up_cap` (INTEGER, default 5)

#### Feature 33: Org Chart Visualization (P2, Small)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** `GET /api/agents/org` returns agent hierarchy as a tree JSON. Dashboard renders an interactive org chart showing reporting lines, status badges, and budget info.
**Data Model:** None — derived from existing `reports_to` field on agents.

### Medium Features (engine + dashboard, 2-4 hours each)

#### Feature 34: Issue Documents (P1, Medium)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Keyed markdown documents attached to issues (e.g., "plan", "research", "spec"). Full revision history with change summaries. Agents can create/update documents during execution. Dashboard document viewer with revision diff.
**Data Model:**
- `documents` — id, title, format (default 'markdown'), latest_body, latest_revision_number, created_at, updated_at
- `document_revisions` — id, document_id, revision_number, body, change_summary, created_at
- `issue_documents` — id, issue_id, document_id, key (UNIQUE per issue)

#### Feature 35: Work Products (P1, Medium)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Track external artifacts linked to issues — PRs, deployments, reports, URLs. Each work product has a type, provider, external ID, URL, review state, and health status. Dashboard shows work products on issue detail.
**Data Model:**
- `issue_work_products` — id, issue_id, type (pr/deployment/report/url), provider, external_id, title, url, status, review_state, is_primary, created_at

#### Feature 36: Goal Hierarchy (P1, Medium)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Four-level goal system: company → team → agent → task. Goals have parent goals (tree), link to projects and issues. Issues trace back to company mission. Dashboard goal tree visualization.
**Data Model:**
- `goals` — id, title, description, level (company/team/agent/task), status (active/completed/archived), parent_id (self-ref), owner_agent_id, created_at, updated_at
- `projects` — add `goal_id` column (nullable FK)
- `issues` — add `goal_id` column (nullable FK)

#### Feature 37: Run Streaming (SSE) (P0, Medium)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Server-Sent Events endpoint `GET /api/runs/:id/stream` that pushes real-time execution events (stdout lines, status changes, token counts) during active runs. Dashboard live run widget replaces polling.
**Data Model:** None new — streams from existing `run_events` table.

#### Feature 38: Kanban Board (P1, Medium)
**Repos:** `overnightdesk`
**Description:** Drag-and-drop Kanban board view for issues. Columns: backlog, todo, in_progress, in_review, done. Drag to change status. Filter by assignee, project, priority. Toggle between list and board views.
**Data Model:** None — frontend only, uses existing issue API.

#### Feature 39: Finance Ledger (P2, Medium)
**Repos:** `overnightdesk-engine`, `overnightdesk`
**Description:** Extend cost tracking beyond simple token counts. Support event kinds: inference_charge, platform_fee, credit_purchase, manual_adjustment. Debit/credit directions. Provider and biller tracking. Dashboard finance summary with breakdowns.
**Data Model:**
- `finance_events` — id, agent_id, event_kind, direction (debit/credit), biller, provider, model, amount_cents, currency, created_at

#### Feature 40: Secrets Management (P1, Medium)
**Repos:** `overnightdesk-engine`
**Description:** Encrypted secret storage with rotation support. Secrets scoped to company, injected into agent environment during execution. API for CRUD and rotation. Never exposed in API responses — write-only after creation.
**Data Model:**
- `secrets` — id, name, encrypted_value, provider (local_encrypted), version, rotated_at, created_at, updated_at

#### Feature 41: Company Export/Import (P2, Medium)
**Repos:** `overnightdesk-engine`
**Description:** Export full tenant configuration (agents, projects, routines, skills, budget policies) as a JSON archive. Import with preview before applying. Enables backup, migration, and template sharing.
**Data Model:** None — serialization of existing entities.

#### Feature 42: Agent Instructions Bundle (P2, Medium)
**Repos:** `overnightdesk-engine`
**Description:** Replace monolithic CLAUDE.md with structured instruction files. Per-agent instruction bundle with named files (identity.md, constraints.md, tools.md). API to manage individual files. Assembled into CLAUDE.md at execution time.
**Data Model:**
- `agent_instruction_files` — id, agent_id, filename, content, created_at, updated_at

#### Feature 43: Per-Task Session Management (P1, Medium)
**Repos:** `overnightdesk-engine`
**Description:** Track Claude Code sessions per issue/task (not just globally per agent). When an agent resumes work on a specific issue, restore the session from that task. Session compaction policy: auto-compact when context exceeds threshold.
**Data Model:**
- `agent_task_sessions` — id, agent_id, issue_id, session_id, session_params (JSON), created_at, updated_at

### Large Features (significant architecture, 4-8 hours)

#### Feature 44: Workspace Isolation (P1, Large)
**Repos:** `overnightdesk-engine`
**Description:** Git worktree management for parallel agent work. Each issue can get its own branch and working directory. Workspace reuse strategies (per-issue, per-project, shared). Setup/cleanup commands. Prevents agents from stepping on each other's filesystem changes.
**Data Model:**
- `project_workspaces` — id, project_id, name, source_type (local/git), cwd, repo_url, repo_ref, setup_command, cleanup_command
- `execution_workspaces` — id, project_id, issue_id, mode, status, cwd, branch_name, created_at

#### Feature 45: Plugin System (P2, Large)
**Repos:** `overnightdesk-engine`
**Description:** Manifest-driven plugin architecture. Plugins can register API endpoints, scheduled jobs, event listeners, and agent tools. Plugin state storage scoped by entity. Plugin lifecycle management (install, configure, enable, disable, uninstall).
**Data Model:**
- `plugins` — id, plugin_key, version, manifest (JSON), status, created_at
- `plugin_config` — plugin_id, config (JSON)
- `plugin_state` — plugin_id, scope_kind, scope_id, key, value
- `plugin_jobs` — plugin_id, job_key, schedule, status, next_run_at
- `plugin_job_runs` — id, job_id, trigger, status, duration_ms, created_at

### New Features (Agentic Primitives Audit, 2026-04-03)

These features were identified by assessing OvernightDesk against universal agentic system primitives (tool registries, permission tiers, session persistence, workflow state, budget tracking, streaming events, system logging, verification harnesses).

#### Feature 46: Pre-Execution Budget Gate (P0, Small) ✅
**Repos:** `overnightdesk-engine`
**Description:** Add pre-execution budget check in `executeWithIssue()` that blocks agents whose `spent_monthly_cents >= budget_monthly_cents` before invoking Claude CLI. Creates full audit trail: failed run, run event, failed issue with dollar-formatted message, paused agent, budget incident. Previously budget enforcement was post-execution only — a single expensive run could blow past the limit.
**Data Model:** None — uses existing budget fields and tables.
**Commit:** `7e306b8` (2026-04-03)

#### Feature 47: Approval-Gated Execution (P1, Medium) ✅
**Repos:** `overnightdesk-engine`
**Description:** Per-agent `approval_mode` field (`none|log|gate`). In `gate` mode, `executeWithIssue()` checks for pending approvals scoped to agent+issue before Claude CLI invocation. Blocked issues stay as `todo` (deferred, not failed). Default `none` — fully backward compatible. Includes migration 017, API validation, config snapshot/rollback support.
**Data Model:**
- `agents` — add `approval_mode TEXT NOT NULL DEFAULT 'none' CHECK (approval_mode IN ('none', 'log', 'gate'))`
- New query: `PendingApprovalsForExecution(agentID, issueID)` — counts pending approvals for agent+issue or agent-level (NULL issue)
**Commit:** `662ac2a` (2026-04-03)

#### Feature 48: Cross-Service Contract Constraint Tests (P1, Medium) ✅
**Repos:** `overnightdesk-SecurityCouncil`
**Description:** Contract tests validating SecurityCouncil's DispatchRequest building against CommunicationModule's validator constraints (title ≤256 bytes, summary ≤500 bytes, body ≤50 items each ≤1024 bytes). Found and fixed 5 real violations: title had no length limit, body items had no per-item or count limit, summary used rune-based truncation that could exceed byte limit, drilldown body passed raw untruncated content.
**Data Model:** None — test-only feature with bug fixes.
**Commit:** `7febca6` (2026-04-03)

**Phase 9 Dependency Graph:**
```
Feature 46 (Budget Gate) → COMPLETE
Feature 47 (Approval Gate) → COMPLETE (depends: 46)
Feature 48 (Contract Tests) → COMPLETE
Feature 27 (Checkout) → COMPLETE
Feature 28 (Config Revisions) → COMPLETE
Feature 29 (Billing Codes) → COMPLETE (unblocks: 39)
Feature 30 (Labels) → COMPLETE
Feature 31 (Wakeup Coalescing) → COMPLETE
Feature 32 (Catch-up) → COMPLETE
Feature 33 (Org Chart) → COMPLETE
Feature 34 (Documents) → COMPLETE
Feature 35 (Work Products) → COMPLETE
Feature 36 (Goals) → COMPLETE
Feature 37 (SSE Streaming) → COMPLETE
Feature 38 (Kanban) → COMPLETE
Feature 39 (Finance Ledger) → COMPLETE
Feature 40 (Secrets) → COMPLETE (Phase.dev cloud)
Feature 41 (Export/Import) → COMPLETE
Feature 42 (Instructions Bundle) → COMPLETE
Feature 43 (Task Sessions) → COMPLETE
Feature 44 (Workspaces) → COMPLETE
Feature 45 (Plugins) → Independent
```

**Critical Path:** ~~Checkout (27) → SSE Streaming (37) → Task Sessions (43) → Workspaces (44)~~ ALL COMPLETE

**Phase 9 Completion Gate:**
- [x] Feature 46: Pre-execution budget gate blocks over-budget agents (engine `7e306b8`)
- [x] Feature 47: Approval-gated execution with per-agent approval_mode (engine `662ac2a`)
- [x] Feature 48: Cross-service contract constraint tests + fixes (SecurityCouncil `7febca6`)
- [x] Feature 27: Atomic issue checkout with 409 conflict (engine `bc0b634`)
- [x] Feature 28: Agent config revision history with rollback (engine `0d2d01e`)
- [x] Feature 29: Billing codes on issues propagated to costs (engine `0d2d01e`)
- [x] Feature 30: Color-coded issue labels (engine `0d2d01e`)
- [x] Feature 31: Wakeup request deduplication (engine `6eac2eb`)
- [x] Feature 32: Routine catch-up policies (engine `6eac2eb`)
- [x] Feature 33: Org chart visualization (engine `6eac2eb`)
- [x] Feature 34: Keyed issue documents with revision history (engine `6fa0b27`)
- [x] Feature 35: Work product tracking on issues (engine `6fa0b27`)
- [x] Feature 36: Goal hierarchy (company→team→agent→task) (engine `6eac2eb`)
- [x] Feature 37: Real-time run streaming via SSE (engine `05a65a7`)
- [x] Feature 38: Kanban board for issues (dashboard `6c2079c`)
- [x] Feature 39: Finance ledger with event kinds (engine `627787f`)
- [x] Feature 40: Phase.dev secrets integration (engine `361c0b9`, `627e0c7`)
- [x] Feature 41: Tenant export/import (engine `9db43de`)
- [x] Feature 42: Structured agent instructions bundle (engine `6fa0b27`)
- [x] Feature 43: Per-task session management (engine `9bd8015`)
- [x] Feature 44: Git worktree workspace isolation (engine `6758478`)
- [ ] Feature 45: Plugin system
- [ ] All features have 80%+ test coverage
- [ ] Dashboard updated for all new features

---

## Phase 10: Tenet-0 Corporate Agent Hierarchy

**Source:** `.docs/tenet-0/sub-agent-architecture.md` (drafted 2026-03-23)
**Companion:** `.docs/tenet-0/infosec-ops-standards.md` (47 testable controls)
**Location:** `/tenet-0/` subdirectory in `overnightdesk` repo
**Event bus:** dedicated PostgreSQL instance on the tenant VM (aegis-prod) — latency-critical inter-department traffic stays local; NeonDB remains for platform metadata
**Dependencies:** Phase 9 complete
**Status:** Planning — architecture doc exists, no implementation yet

### Scope clarification — Tenet-0 only

**Tenet-0 is the platform itself** (Gary's business running on aegis-prod). It is the "zeroth tenant" that eats its own dog food. Phase 10 builds the corporate hierarchy *for Tenet-0 only*, covering:
- Gary's business operations (billing, deployment, content, support)
- Platform-wide security (SecOps, the 47 InfoSec controls)

**Customer tenants are NOT in scope for Phase 10.** Each customer tenant has its own perspective and determines its own organizational model. **The corporate hierarchy is NOT a universal tenant pattern** — most early customer tenants (e.g., Mitchell's Diamond Sales) will not want or need it. Future phases may offer the corporate-hierarchy model as an opt-in template, but it is never mandatory.

**Naming note:** "Tenet" (a guiding principle/doctrine) is a deliberate pun — Tenet-0 is the doctrine the platform operates under and the frame through which it treats customer tenants.

### Architecture summary

Agent Zero is promoted from "the tenant's agent" to **President/CEO** of Tenet-0's corporate hierarchy on the aegis-prod VM. Sub-agents are modeled as departments (Operations, Technology, Sales & Marketing, Customer Support, Finance) communicating via a PostgreSQL LISTEN/NOTIFY event bus. Post-hoc constitutional review, not pre-approval. Independent SecOps auditor sits outside the hierarchy.

**Vision:** The platform stops being a thin Vercel frontend around a Go engine and becomes an autonomous organization that runs the business. Each department runs multi-step workflows within constitutional policies. Platform-side dashboard evolves from "status panel" to "boardroom" — department health, event streams, approval queues, P&L, SLA dashboards.

**Architectural Approach:**
- PostgreSQL-native event bus (LISTEN/NOTIFY + events table) on the tenant VM — no Redis, no RabbitMQ, no NeonDB round-trip
- Every department embeds the Tenet-0 constitution in its system prompt
- Token budget governor per department (allocation strategy TBD — see Deferred Decisions)
- Departments run as isolated processes on the same VM (same Docker network as engine)
- This is the right surface for the **Vercel advisor tool** — multi-step agentic executors with cost sensitivity; Haiku+Opus-advisor becomes a default pattern for each department

### The Tenet-0 Constitution

The constitution is a file in `/tenet-0/shared/constitution.md`. It governs:
- **How Gary's business builds** — test-first, security as a feature, no shortcuts
- **How Gary's business acts** — post-hoc review, pre-approval only for listed exceptions
- **How Gary's business treats customer tenants** — Data Sacred, credentials never touched, honest status reporting, no surveillance

It is loaded into every Tenet-0 agent's system prompt at startup. Event-bus rejection enforces constitutional compliance at the protocol level (e.g., Finance cannot publish `payment.outbound` without `president.approved` in the event chain).

### Phase 10 Rollout Sub-Phases (per architecture doc)

#### Phase 10.0 — Foundation

**Features 49–51 (proposed):**

- **Feature 49: Event Bus + Constitution + Token Governor (P0, Large)**
  PostgreSQL event bus schema, publish/subscribe helper library (Go + TypeScript clients), constitution document baked into every agent prompt, per-department token spend governor.

- **Feature 50: President Scaffolding (P0, Medium)**
  Agent Zero's role upgraded to President: event consumer, report aggregator, approval workflow, department healthcheck poller, escalation handler.

- **Feature 51: Department Interface Contract (P0, Small)**
  Every department implements `healthcheck`, `report`, `handle_event`. Shared Go + TypeScript interfaces, lifecycle contract, crash-restart semantics.

#### Phase 10.1 — MVP (product runs autonomously)

- **Feature 52: Operations Department (P0, Medium)**
  Wrap existing Engine + SecurityTeam in the department interface. Publish `job.completed`, `job.failed`, `security.alert`, `scan.blocked`, `sla.breach` to the bus. No rewrite — additive event publishing.

- **Feature 53: Technology Department (P0, Large)**
  New department. Provisioning, deprovisioning, VM health, container lifecycle, deployment pipeline, security patching, uptime SLA. Subscribes to `fin.payment.received` / `fin.subscription.cancelled` / `president.deploy.approved`.

#### Phase 10.2 — Build Demand

- **Feature 54: Sales & Marketing Department (P1, Medium)**
  Marketing agent generates content, manages waitlist, runs landing page. No customer-facing operations — demand-building while Phase 10.1 hardens.

#### Phase 10.3 — Open for Business

- **Feature 55: Customer Support Department (P1, Medium)**
  Ticket triage, customer replies, onboarding, churn prevention. Multi-step reasoning with draft+delay patterns (30-min review window, President intercept).

- **Feature 56: Finance Department (P1, Large)**
  Stripe reconciliation, P&L, forecasting, refund handling (auto under $X, President-approval over $X). No outbound payments without President approval.

#### Phase 10.4 — Independent Audit

- **Feature 57: SecOps Auditor (P0, Medium)**
  Sits outside the department hierarchy. Read-only observer on the entire event bus. Audits against the 47 InfoSec & Ops controls. Can raise `secops.violation.critical` → automatic department freeze that the President cannot suppress without documented justification.

### Phase 10 Dependency Graph

```
49 (Event Bus) ─┬→ 50 (President)
                ├→ 51 (Dept Interface)
                ├→ 52 (Ops) ─┐
                ├→ 53 (Tech) ┤
                ├→ 54 (S+M)  ├→ 57 (SecOps — observes all)
                ├→ 55 (Supp) ┤
                └→ 56 (Fin) ─┘
```

**Critical Path:** 49 → 50 → 51 → (52 || 53) → 57

### Phase 10 Completion Gate

- [ ] Feature 49: PostgreSQL event bus live, ≥1 publisher and ≥1 subscriber wired
- [ ] Feature 50: President agent consumes events, aggregates reports, enforces approvals
- [ ] Feature 51: All departments implement the shared interface
- [ ] Feature 52: Operations publishes job/security events to the bus
- [ ] Feature 53: Technology provisions/deprovisions from `fin.payment.received` events
- [ ] Feature 54: Sales & Marketing runs waitlist + content pipeline autonomously
- [ ] Feature 55: Customer Support handles tickets with constitutional policies
- [ ] Feature 56: Finance reconciles Stripe, auto-approves refunds under policy limit
- [ ] Feature 57: SecOps audits against all 47 controls, can trigger department freeze
- [ ] Constitutional violations in event chain cause event rejection at bus level
- [ ] Token budget governor active per department with auto-kill on overage
- [ ] Platform dashboard shows department health, event stream, approval queue
- [ ] Advisor tool integration evaluated per department (cost lever)

### Resolved Decisions (2026-04-14)

- **Location:** `/tenet-0/` subdirectory in `overnightdesk` repo — not a new repo
- **Event bus Postgres:** dedicated instance on aegis-prod VM, not NeonDB (latency-critical inter-department messaging stays local)
- **Scope:** Tenet-0 only (Gary's business operations + platform security). Customer tenants are out of scope for Phase 10.
- **Per-tenant corporate hierarchy:** NOT a universal pattern. Early customer tenants (Mitchell's, etc.) will not have it. Future phases may offer it as an opt-in template.
- **Constitution:** file on disk at `/tenet-0/shared/constitution.md`, loaded into every Tenet-0 agent's system prompt at startup. It is Tenet-0's guide for how the platform builds, acts, and treats customer tenants.

### Deferred Decisions

- **Token budget allocation strategy** — per-department caps are in Feature 49, but the specific dollar values, soft-warn thresholds, and rollover/rebalancing rules will be decided during `/speckit-specify 49-event-bus-constitution-governor` based on observed usage.

### Future Phase (not Phase 10)

- **Per-tenant organizational templates** — after Tenet-0 is proven, optionally expose the corporate hierarchy as a selectable template that a customer tenant can adopt. Most tenants will decline; heavy users (agencies, multi-founder startups) may opt in. Scope for Phase 11+ if customer demand emerges.

---

## Phase 11: Multi-Tenant Platform Foundation & Messaging Refactor

**Source:** `docs/architecture/messaging-refactor-plan.md` (drafted 2026-04-16)
**Dependencies:** Phase 9 complete; runs in parallel with or before Phase 10
**Status:** Planning — architecture doc drafted, 4 features scoped (58–61), no implementation yet
**Trigger:** Inbound messaging bypasses securityteam (acceptable for operator-only tenants today, breaks when customer-facing email/messaging ships); engine is single-tenant monolith with no platform/tenant role separation; bridges embedded per-tenant don't scale to N customers.

### Scope clarification — Platform infrastructure, not tenant internals

Phase 11 builds the **multi-tenant infrastructure underneath the platform**:
- A new `overnightdesk-platform-orchestrator` service that owns tenant lifecycle, registry, JWT broker, and fleet operations
- Extraction of all bridge code (Telegram, Discord, email) from per-tenant containers into the shared `overnightdesk-communicationmodule`
- `overnightdesk-securityteam` upgraded to enforce per-channel screening policies on all customer-facing inbound/outbound traffic

**Phase 11 does NOT touch the per-tenant agent org chart.** That capability is already in the engine (Feature 33 org chart, Feature 36 goal hierarchy, Feature 47 approval gates, Feature 44 git-worktree workspaces) and is consumed by Phase 10 inside Tenet-0. Phase 11 sits one layer above: it manages tenants, not agents within tenants.

**Relationship to Phase 10:**
- Phase 10 (Tenet-0 Corporate Hierarchy) builds President + departments inside one tenant container, with an internal Postgres LISTEN/NOTIFY event bus
- Phase 11 builds the cross-tenant control plane (provisioning, registry, messaging routing) that runs above all tenants
- They are independent: Phase 11 can ship before, after, or in parallel with Phase 10
- When both exist, Phase 10's Technology Department uses Phase 11's provisioning API to onboard new customer tenants

### Architecture summary

```
PLATFORM-ORCHESTRATOR (new repo)
  ├── tenant registry, provisioning, JWT broker, fleet ops
  ▼
TENANT N (engine, slimmed)  ◄──gRPC──►  COMM-MODULE  ◄──HTTP──►  SECURITYTEAM
  - agents (org chart from              - all bridges            - channel policies
    Phase 9 stays here)                 - inbound adapters       - inbound/outbound
  - workspace, tenant.db                - canonical messages       screening
  - NO bridges                          - durable inbound queue  - approval queue
                                                ▲
                                                │
                                            NGINX (TLS)
                                                ▲
                                                │
                                  External (Telegram, Discord, Email)
```

### Features

#### Feature 58: Platform Orchestrator Binary (P0, Large)
**Repos:** `overnightdesk-engine` (new `cmd/orchestrator/main.go` binary, new `internal/orchestrator/` package, shared utilities moved into `internal/shared/`)
**Description:** Add a second binary to the engine repo that owns platform-level concerns. Same Docker image builds both `cmd/engine/` (tenant binary, existing) and `cmd/orchestrator/` (platform binary, new) via build ARG. Repurposes the existing zombie `overnightdesk-engine` container by snapshotting its tenant.db for archive, renaming the docker-compose service to `overnightdesk-platform-orchestrator`, and changing its `command:` to run the new binary. REST API: `GET/POST /api/tenants` (provisioning, suspend, resume), tenant registry (`GET /api/registry/agents`, `GET /api/registry/channels`, `GET /api/registry/route?channel_instance=X`), JWT broker (`POST /api/auth/token`, `POST /api/auth/rotate`), fleet monitoring (`GET /api/fleet/health`, `GET /api/fleet/usage`). Wraps existing aegis-prod docker-compose flow for tenant provisioning. EdDSA JWT signing with key rotation. Persists to a new `platform_orchestrator` database (tenants, tenant_agents, channel_routes, jwt_signing_keys tables). Package boundary enforced via `depguard` lint: `internal/orchestrator/` cannot import from `internal/tenant/` and vice versa.
**Data Model:** New database, new tables — see plan doc §Schema Changes. Engine repo grows: `cmd/orchestrator/`, `internal/orchestrator/`, `internal/shared/` (refactored from existing utility code).
**Dependencies:** None (greenfield code, existing infra).
**Unblocks:** 59, 61 (provides JWT broker for tenant↔comm-module auth).

#### Feature 59: Communication-Module Bridges + Inbound API (P0, Large)
**Repos:** `overnightdesk-communicationmodule`
**Description:** Move Telegram + Discord bridge code from `overnightdesk-engine/internal/{telegram,discord}/` into comm-module. Add IMAP/SMTP email adapter (net new). Add `Communication` gRPC service with `SendMessage`, `SubscribeInbound` (server-streaming), `ListChannels`. Build durable inbound queue (Postgres or SQLite) so a tenant restart doesn't lose messages. Channel registry table. New nginx route `/webhooks/telegram/*` → securityteam → comm-module. Old route to tenant-0:8080 stays live for rollback.
**Data Model:** New tables — `channels`, `inbound_queue`, `outbound_log` — see plan doc §Schema Changes.
**Dependencies:** 58 (JWT broker for tenant auth), 60 (securityteam screening middleware).
**Unblocks:** 61 (tenant client).

#### Feature 60: SecurityTeam Channel Policies + Screening (P0, Medium)
**Repos:** `overnightdesk-securityteam`
**Description:** Add channel-policies.toml config (versioned, hot-reload on SIGHUP). Internal API `POST /screen/inbound` and `POST /screen/outbound` returning `{action: allow|deny|modify, modified_payload?, reason}`. Wire as mandatory middleware in comm-module's inbound and outbound paths. Operator-only channels skip content screening (just enforce `allowed_user_ids`); public channels (email) get full screening using the existing email-security-pipeline staging-poller pattern. Approval queue for high-stakes outbound (Mitchell's wholesale diamond price quotes).
**Data Model:** Config-file driven; existing approval queue tables reused.
**Dependencies:** None for the screening API itself; 59 wires into it.
**Unblocks:** 59 (comm-module integration).

#### Feature 61: Tenant-Engine De-Bridge + Multi-Tenant Hardening (P0, Medium)
**Repos:** `overnightdesk-engine`
**Description:** Add `internal/commclient/` — gRPC client that subscribes to comm-module inbound stream and sends outbound. Wire inbound stream into existing issue-creation path (same code triggered today by `/telegram/webhook`). Gate embedded `internal/{telegram,discord}/` packages behind `EMBEDDED_BRIDGES=true` flag (default false). Add `tenant_id` column to `agent_jobs`, `runs`, `cost_events`, `activity_log` for cross-container queries. Migrate from `BEARER_TOKEN` env var to JWT issued by platform-orchestrator (cached with TTL). Migrate Tenet-0: register channels in comm-module, transfer bot tokens, swap webhook URL at BotFather, restart with `EMBEDDED_BRIDGES=false`. Final cleanup: delete `internal/telegram/` and `internal/discord/` packages.
**Data Model:**
- Migrations: add `tenant_id TEXT NOT NULL DEFAULT 'tenet-0'` to listed tables (backfill default for existing data)
- Removes: `internal/telegram/` and `internal/discord/` packages (after migration verified)
**Dependencies:** 58, 59, 60.
**Unblocks:** Phase 11 cleanup gate.

### Phase 11 Dependency Graph

```
58 (Platform Orchestrator) ─┬→ 59 (Comm-Module Bridges + Inbound)
                            │       ▲
                            │       │
                            └→ 60 (SecurityTeam Policies) ──┘
                                                 │
                                                 └→ 61 (Tenant-Engine De-Bridge)
```

**Critical Path:** 58 → (59 ‖ 60) → 61

### Phase 11 Completion Gate

- [ ] Feature 58: platform-orchestrator running on aegis-prod, Tenet-0 registered, JWTs mintable, provisioning API can spawn a test tenant
- [ ] Feature 59: synthetic Telegram webhook → securityteam → comm-module → gRPC stream → test consumer receives canonical message
- [ ] Feature 60: channel-policies.toml drives screening decisions; operator-only fast-path < 50ms p95; public-channel full-screen path tested
- [ ] Feature 61: Tenet-0 Telegram + Discord work end-to-end via new path; embedded bridge code deleted from engine; `EMBEDDED_BRIDGES` flag removed
- [ ] Email channel `zero@overnightdesk.com` receives mail via securityteam screening, replies sent via SMTP
- [ ] `overnightdesk-engine` zombie container killed (replaced by platform-orchestrator)
- [ ] All self-check skills updated to query comm-module for bridge status
- [ ] Documentation: CLAUDE.md files updated across all 4 affected repos; architecture plan doc archived as "Implemented"
- [ ] Test coverage ≥ 80% on all new code in all 4 repos

### Resolved Decisions (2026-04-16)

- **Transport tenant ↔ comm-module:** gRPC (server-streaming for inbound). Comm-module already runs gRPC :9090.
- **Fate of shared `overnightdesk-engine` container:** repurpose, don't kill. Snapshot its `tenant.db` to aegis-prod `/tmp/zombie-engine-snapshot-<date>.db` for 30-day archive, then rename the docker-compose service to `overnightdesk-platform-orchestrator` and change its `command:` to run the new orchestrator binary. The container slot is reused; no new container in docker-compose.
- **Code organization (Option C, not Option A or B):** same `overnightdesk-engine` repo, two binaries — `cmd/engine/` (existing tenant binary) and `cmd/orchestrator/` (new platform binary). Shared utilities live in `internal/shared/`. Clean separation enforced via `depguard` lint rule preventing cross-imports between `internal/tenant/` and `internal/orchestrator/`. Per Gary: "engine was intended to do the platform-orchestrator role work" — Option C completes that original intent without spinning up a new repo.
- **Auth model:** Bearer token initially (already in tenant env), migrate to JWT once platform-orchestrator's broker exists. EdDSA signing with key rotation.
- **Inbound delivery semantics:** at-least-once with `message_id` idempotency. Tenants must de-duplicate.
- **Conversation state:** two-store model. Comm-module persists canonical raw messages (audit log, cross-channel, operator visibility). Tenants keep their own working memory in `tenant.db`. No single source of truth.
- **`tenant_id` schema rollout:** add only to tables platform queries cross containers (`agent_jobs`, `runs`, `cost_events`, `activity_log`). NOT retroactively to every table — most are scoped per-container so `tenant_id` is implicit.
- **Multi-tenant design from day one:** do not optimize phase ordering around Agent One's ship date. Build the right architecture; Agent One ships when Phase 11 is ready or stays on the legacy path until then.

### Deferred Decisions

- **JWT key rotation cadence and TTL** — pin during `/speckit-specify 58-platform-orchestrator`. Likely 24h tokens, weekly key rotation, 7-day key retirement window.
- **Inbound queue storage backend in comm-module** — Postgres (consistency with platform-orchestrator) vs SQLite (simpler, fits comm-module's existing `tenant.db` pattern). Decide during `/speckit-plan 59`.
- **Email provider for Phase 11.3** — IMAP/SMTP direct vs SES vs Postmark. Decide during `/speckit-specify 59` based on deliverability + cost.

### Future Phase (after Phase 11)

- **HA platform-orchestrator** — current spec is single instance; add active-passive failover when tenant count justifies it.
- **Cross-region tenant placement** — platform-orchestrator could route tenant containers to closest region; out of scope for v1.
- **Per-tenant organizational templates** — already deferred from Phase 10; relevant once multi-tenant infra exists.

---

## Completion Summary

The phase inventory below is historical planning context, not a claim that each
listed surface is current production architecture. Features 020 and 021 have
the authoritative July 2026 Open WebUI and canonical-identity evidence.
Feature 022 is deployed and complete through T050. Authenticated owner
acceptance passed on 2026-07-22. The
production platform standard remains authoritative for live Aegis behavior.

### Commit History

| Phase | Commits | Features |
|-------|---------|----------|
| Phase 1 | `35dc58d`...`9183817` | Schema, Auth, Email |
| Phase 2 | `70dfb54` | Stripe Payments |
| Phase 3 | `e91bf04`, `5e12925` | Provisioning, Onboarding |
| Phase 4 | `af34533` | Dashboard, Bridges |
| Phase 5 | `b6978dc` | Fleet Monitoring, Usage Metrics |
| Reviews | `4028d89`, `749a2cb` | Code quality, security, performance fixes |
| Phase 6 | `10ebadf`, `f65a59d` | Invite-only hardening, contract tests (Features 11-12) |
| Phase 9 | engine `7e306b8` | Feature 46: Pre-execution budget gate |
| Phase 9 | engine `662ac2a` | Feature 47: Approval-gated execution |
| Phase 9 | SC `7febca6` | Feature 48: Contract constraint tests + fixes |
| Phase 9 | engine `bc0b634` | Feature 27: Atomic issue checkout |
| Phase 9 | engine `05a65a7` | Feature 37: SSE run streaming |
| Phase 9 | engine `9bd8015` | Feature 43: Per-task session management |
| Phase 9 | engine `6758478` | Feature 44: Workspace isolation |
| Phase 9 | engine `6eac2eb` | Features 31, 32, 33, 36: Wakeup coalescing, routine catch-up, org chart, goal hierarchy |
| Phase 9 | engine `6fa0b27` | Features 34, 35, 42: Issue documents, work products, instruction files |

### Historical Remaining Operational Work (2026-04 snapshot)

- [ ] Oracle Cloud provisioner shell scripts (adapt from ironclaw-saas)
- [ ] Production env vars in Vercel
- [ ] Apply migrations 0003 + 0004 to production Neon DB
- [ ] Stripe Dashboard setup (products, prices, webhook, Customer Portal)
- [ ] Dead-man's switch cron on Oracle VM
- [ ] Engine API: add `created_after` date filtering for jobs/conversations

### Known Limitations

- **Usage collection client-side filtering:** Engine API lacks date-filtered queries. `collectInstanceUsage()` fetches up to 100 items and filters in JS. Undercounts at >100 daily jobs per tenant.
- **Rate limiters are in-memory:** Vercel serverless functions use ephemeral `Map<string, number[]>`. Rate limits reset on cold starts. Acceptable at current scale (<100 users).
- **Dead-man's switch requires Oracle VM:** Shell script runs independently of the app on the provisioner host.
