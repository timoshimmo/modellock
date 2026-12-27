# Private run record · revision 1

Copy into the [controlled store](lab.md#evidence-storage-and-custody) per attempt. Extends the [test evidence template](../../templates/test-run-evidence-template.md). Use explicit units, UTC timestamps and immutable references. Give a reason for every inapplicable field. Missing required evidence blocks a positive verdict.

| Group | Complete in run.md or link to a sealed attachment |
|---|---|
| Identity | Campaign, experiment, unique run and logical job IDs, attempt number, parent, pair or mutation ID, gate, tester, start and finish |
| Scope | PRD versions, requirement and test IDs, subset exercised, expected result per assertion, negative control, predeclared decision rule, policy and approval references |
| Inputs | Request and instance, SHA-256, rights review, oracle and partition, companion manifest, source build, route, exporter settings, variant, chain of custody |
| Environment | Revision, image digest, OS, dependency lock, scanner, cap profile, CPU, RAM, GPU, driver, device or browser if used, adapter, renderer and verifier builds |
| Replay | Preconditions, exact sanitized invocation and steps, configuration hashes, random seeds, clock, sample order, cache state and teardown |
| Observations | Actual assertions, warnings, losses, eligibility and reasons, source and baseline hashes, manifest, override/version, evaluated scene, separate geometry, camera and appearance reports, output digests |
| Measurements | Raw telemetry, units, stage timings, memory peaks, concurrency, failures, cost inputs and reconciliation per [benchmark](benchmark.md) |
| Review | Logs, screenshots, artifact references, discrepancies, defect, retest ID, independent reviewer and date, limitations, expiry, next action |

Use PASS, PASS_WITH_WARNINGS, FAIL, BLOCKED or NOT_RUN per test. A properly denied operation can pass a negative assertion while the asset remains blocked. Keep test outcomes separate from verification state and release recommendation. Report planned, attempted, failed, blocked and missing cases separately.

Seal manifest.json over the retained payload excluding itself and later attestations. Each entry has relative path, bytes, SHA-256, media type and classification. Reject duplicate paths and missing or extra payloads. The independent index binds run ID, manifest digest, storage generation, access policy, retention date and signed reviewer attestations. Append corrections via superseding runs. Verify digests and permission again before replay.
