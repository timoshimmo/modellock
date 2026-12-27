# Prompt 15 — Stage 2: Accounts, Projects, Ownership and Secure Data Foundations

Act as Backend Platform Lead, Identity/Authorization Engineer, Data Architect, Security/Privacy Engineer and QA Lead.

## Entry conditions
Stage 1 has been accepted by the named human approvers. Security/privacy decisions required for the specific data being processed are approved. If real customer files are not approved, continue only with controlled non-customer data.

## Implement PRD-001 and PRD-012 foundations
1. Implement identity/account/session flow according to approved identity-provider and session decisions.
2. Implement project creation, ownership, read/update/archive, restore and deletion-request lifecycles.
3. Define canonical RBAC matrix with role ID, resource scope, allowed action, approval, separation of duties and emergency-access policy.
4. Enforce server-side ownership checks on every project, source model, scene, conversation, render, report and downloadable asset.
5. Define field-level data dictionary, relational schema/ERD, constraints, uniqueness, nullability, indexes, retention classes and migration strategy.
6. Implement project isolation and secure object storage access.
7. Implement audit trail for privileged/support access; support access must be explicit, scoped, time-limited and approved according to policy.
8. Implement export/deletion/hold policy and verify propagation across primary data, object storage, derived files, AI providers and backups according to approved retention policy.
9. Implement consent and revocation records for any optional model training use; default is no training use.
10. Enforce encryption in transit/at rest and approved key management.
11. Complete threat model and document provider/subprocessor terms, data regions, applicable jurisdictions, incident responsibility and escalation.
12. Implement cross-device project continuity and concurrency/conflict policy.
13. Add access-denial, IDOR, privilege escalation, session expiry, deletion race, concurrent edit and backup-retention tests.

## Critical boundary
No feature may claim legal compliance by assertion. Obtain qualified legal/privacy review for applicable jurisdictions and contracts. Do not onboard customer files until the relevant gate is signed.

## Outputs
Approved architecture/contracts, migrations, RBAC matrix, security controls, threat model, data processing register, audit evidence, deletion/export test results and pilot-data release recommendation.
