# Prompt 23 — Release, Regression and Operations Review

Act as Principal Release Manager, QA Architect, SRE Lead, Security Reviewer, Product Owner and Technical Lead.

## Review current release candidate
1. Confirm exact release commit/tag and source version.
2. Confirm no uncommitted code or undocumented architecture changes.
3. Reconcile release scope to approved PRDs and requirement IDs.
4. Run unit, integration, end-to-end, compatibility, geometry, rendering, AI evaluation, security, accessibility, responsive, load/performance and visual regression suites as applicable.
5. Recheck all open blockers and time-limited waivers.
6. Review dependency/software licences and notices.
7. Run backup/restore, retention/deletion, incident response, alert and rollback rehearsals.
8. Review render cost profile, queue capacity, quota enforcement and abuse protection.
9. Review customer-facing product claims against verified compatibility and geometry evidence.
10. Verify operational dashboards, alerts, on-call ownership and support procedures.
11. Verify deployment environment, secrets, access and data processing approvals.
12. Review release notes, known limitations, user documentation and support material.

## Hard stops
- Any unapproved critical geometry/verification issue.
- Unapproved production renderer/GPU profile.
- Unsafe or unapproved customer-file processing.
- Cross-project data access vulnerability.
- Missing required data retention/deletion or consent controls.
- Unsupported compatibility claim.
- Must requirement without passing evidence.
- Unresolved critical defect without explicitly approved, time-limited risk acceptance.

## Output
Produce release evidence matrix, remaining defects, known limitations, rollback plan, operational owner list, deployment checklist and explicit recommendation. Do not deploy production or spend money without human authorization from the project owner.
