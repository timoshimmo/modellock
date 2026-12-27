# Prompt 20 — Stage 2: Pilot Entitlements, Usage Ledger, Administration and Analytics

Act as SaaS Platform Engineer, Billing/Entitlements Specialist, Product Analytics Engineer, SRE/Operations Engineer and Security Reviewer.

## Implement PRD-010 and PRD-011 at the approved pilot scope
1. Obtain founder/product decision on complimentary vs paid pilot; pilot duration, user allowance, render types, usage limits and policy for failed/cancelled/retried renders.
2. Until that decision is approved, implement only a configurable pilot-entitlement abstraction and test fixtures; do not add a payment provider or charge users.
3. Create an append-only usage ledger with reservation, settlement, adjustment, reversal and reconciliation semantics.
4. Attribute cost to render attempt/profile/worker and distinguish estimated from actual cost.
5. Prevent retry and cancellation races from double-counting usage.
6. Implement plan/allowance display and server-side entitlement checks.
7. Keep payment provider and tax/currency decisions gated until a paid release is approved.
8. Create canonical admin RBAC matrix and time-limited support access flow. Prohibit casual customer-data access and audit all privileged access.
9. Implement registry publication review, job monitoring, permitted diagnostics and user support resolution records.
10. Define versioned product/operational event dictionary: event ID, trigger, actor, required/optional fields, privacy class, dedupe key, retention, metric formula and owner.
11. Implement dashboards for activation, upload/import outcomes, workflow completion, AI proposal acceptance/rejection, render success/failure, verification outcomes, usage, latency, queue health, GPU cost and customer retention.
12. Ensure telemetry avoids unnecessary model geometry, prompts or confidential customer data; honour consent and retention.
13. Configure actionable alert thresholds only after measurable baselines and owners are approved.
14. Create on-call and runbooks for import/renderer/AI/provider/storage incidents.

## Acceptance
Usage records reconcile with render attempts and retries. Admin/support role access is least-privilege, scoped, time-limited and audited. Analytics definitions are consistent and privacy-approved. No paid charge can occur without an approved plan/provider configuration and explicit commercial release authorization.
