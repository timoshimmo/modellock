---
name: release-gate
description: Conduct an independent MODELLOCK stage, pilot or production release evidence review. Use before advancing a stage or shipping a release.
---

# Release gate review

1. Confirm release scope, commit, PRD versions and required requirement IDs.
2. Inspect test evidence, fixture hashes, compatibility profiles, geometry verification, renderer/GPU benchmarks, AI evaluations, security/privacy, design/accessibility and operational readiness as relevant.
3. Distinguish `PASS`, `PASS_WITH_WARNINGS`, `FAIL`, `BLOCKED` and `NOT_RUN`.
4. Reconcile every critical blocker; time-limited waivers need named authority, expiry and mitigation.
5. Confirm rollback, observability, support and customer-facing claims.
6. Produce a gate matrix with owner, evidence, threshold, result, defect and approver.
7. Do not let implementers self-certify critical geometry, security or release gates.
