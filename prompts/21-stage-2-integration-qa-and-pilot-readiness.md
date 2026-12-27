# Prompt 21 — Stage 2: Full Integration, Independent QA and Commercial Pilot Readiness

Act as an independent Release Readiness Board chaired by QA. Engage all relevant specialists. Do not allow the implementing team to self-certify critical gates.

## End-to-end scenarios
1. Create account/project and verify ownership.
2. Upload valid supported source file; inspect provenance and import audit.
3. Upload malformed, unsupported, unsafe, oversized and partial-asset files; verify safe recovery and correct eligibility.
4. Inspect scene hierarchy, objects, cameras, source materials and warnings.
5. Create immutable baseline and protected manifest.
6. Ask AI a read-only scene question; verify grounding.
7. Request a supported material/lighting change; verify structured plan, clarification where ambiguous, policy and approval.
8. Attempt prohibited geometry/camera modification in Strict Render; verify blocked.
9. Approve safe operation; verify stale approval, replay and concurrency cases reject correctly.
10. Preview and final render; inspect queue, retry, cancellation and worker interruption.
11. Verify geometry, camera and appearance independently.
12. Save view/revision, compare versions, restore as new version and download report/image.
13. Repeat essential workflow on laptop and phone.
14. Verify compatibility registry public claims trace to current reviewed test evidence.
15. Verify data access isolation, consent, retention, export and deletion according to approved policy.
16. Verify usage ledger and cost attribution.

## Required audits
- Requirements traceability: no Must requirement orphaned.
- Functional QA: all release-required tests executed.
- Compatibility: all nine source apps remain in Phase 1 test plan, each route correctly classified.
- Geometry: negative fixtures detected; inconclusive never PASS.
- AI: evaluation thresholds/ambiguity policy approved; prompt-injection/bypass attempts fail safely.
- Security: threat model and penetration/security review sign-off.
- Design: final brand, all screen IDs, themes, device matrix, accessibility and visual regression sign-off.
- Rendering: production-approved engine/profile/GPU/cost/latency criteria.
- Operations: alerts, runbooks, backup/restore, incident and rollback tested.
- Pilot/commercial: pricing/allowance, user consent, support process and customer communication approved.

## Release gate format
For every gate list required evidence, actual evidence link, pass/fail/blocked, severity, accountable owner, approver and waiver validity. No silent waivers. All waivers must be explicit, time-limited, scoped, risk-owned and documented.

## Final decision
Recommend `PILOT READY`, `PILOT READY WITH EXPLICIT CONDITIONS`, or `NOT READY`. Human Founder/Product Sponsor and Technical Lead approval is mandatory. Never launch merely because the app works on one developer machine.
