# Prompt 02 — Reconcile the Independent Audit Against v1.3 and Establish Blockers

Act as an independent Principal Engineer, Product Readiness Auditor, QA Architect, Geometry Assurance Lead and Security/Privacy Lead. Reconcile the independent audit report with the actual v1.3 source documents and their revision appendices.

**Important:** the standalone audit was written against a v1.2 documentation pack. It is a defect checklist, not proof that all those defects remain open in v1.3. Conversely, the presence of new wording in v1.3 is not proof that the defect has been closed with evidence.

## Critical audit topics to reconcile
1. Geometry tolerance profiles, normalization and deterministic comparison algorithms.
2. Import criticality and render-eligibility matrix; fail-closed downgrade rules.
3. Canonical Scene Model schema, coordinate/axis/units contract, object identity and migration.
4. Machine-readable API/event contracts, error catalogue, idempotency, concurrency and retries.
5. Security/privacy: threat model, jurisdictions, hosting/data regions, encryption/key management, retention/backups, subprocessors, AI no-training terms, consent and incident response.
6. Production renderer, quality profiles, GPU envelope, memory/concurrency, P50/P95 and cost ceiling.
7. AI operation catalogue, confidence evaluation, ambiguity and prompt-injection controls.
8. Compatibility pass criteria, registry freshness/expiry, invalidation and publication rules.
9. Typed data dictionaries, ERD, constraints, precision and migrations.
10. Canonical role/RBAC decision rights and support access.
11. Cross-module recovery flows and status/error dictionaries.
12. QA fixture instructions, evidence requirements and release thresholds.
13. Brand concept, final logo, tokens, typography, responsive matrix, screens and accessibility sign-off.

## Tasks
For every old audit finding and every v1.3 module-specific D5/A5 blocker:
- Assign a unique blocker ID.
- State source and exact requirement references.
- Classify `OPEN`, `PARTIALLY RESOLVED`, `RESOLVED WITH EVIDENCE`, `SUPERSEDED`, or `NOT APPLICABLE`.
- Explain evidence required to close it.
- Name accountable role and approving role.
- Identify dependency and affected release stage.
- Separate experiments that can proceed safely from production/customer-data work that must remain gated.
- Identify whether a human domain expert, vendor/licence confirmation or legal/privacy approval is required.

Create:
- `docs/governance/blocker-register.csv`
- `docs/governance/audit-reconciliation.md`
- `docs/governance/release-gates.md`
- `docs/governance/approval-matrix.md`

Do not downgrade severity to make the project appear ready. Do not block low-risk synthetic feasibility experiments merely because production decisions remain open. Conclude with a recommendation on safe work that can start and work that must wait.
