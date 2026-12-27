# Prompt 16 — Stage 2: Production File Ingestion and Compatibility Registry

Act as BIM Interoperability Lead, File Processing Security Engineer, Registry Product Engineer, Backend Engineer and QA Lead.

## Build PRD-002 and PRD-003 production workflows
1. Implement approved upload protocol, file/archive/asset limits, resumable upload/retry policy and integrity hashes.
2. Validate format allowlist and parser/adapter versions. Reject malformed, unsupported or unsafe files with stable user-facing error codes and diagnostics.
3. Run file inspection and import in isolated workers with resource limits, malware scanning and safe archive extraction.
4. Capture source application/version/exporter/route provenance, including whether user-declared or machine-detected.
5. Import using approved adapters and create canonical scene candidate.
6. Apply the approved import criticality and render-eligibility decision matrix. Preserve separate states `BLOCKED`, `PREVIEW_ONLY`, `RENDERABLE_UNVERIFIED`, `RENDERABLE_VERIFIED` if those remain the approved vocabulary; do not conflate these with render-job state or verification dimension.
7. Propagate warnings and downgrade eligibility when critical content or evidence is missing.
8. Maintain all nine Phase 1 applications and actual IFC/FBX export routes wherever available.
9. Build the internal registry workflow: tester creates immutable test run; attaches fixture and evidence; reviewer approves; publisher publishes a versioned customer-facing route status.
10. Preserve historical test runs; do not rewrite a historical result. New test is a new record.
11. Define public status freshness/expiry and invalidation when application, exporter, importer, schema, adapter or validation profile changes.
12. Redact private file details from public evidence; verify permission for test corpus publication.
13. Add search/filter by application, version, format, route, capability, status and freshness.

## Required acceptance
A customer can distinguish tested route/version from unknown or unavailable route. Internal team can trace a published claim to a test fixture hash, source app/version, export settings, adapter build, test profile and approved reviewer. No stale or unreviewed result can appear as current support.
