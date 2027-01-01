# Prompt 13 · Atrium 01 rendering and verification

[Local setup and walkthrough](README.md) · [Task](../../prompts/13-stage-1-render-verify-end-to-end.md) · [Review](../../harness/code_review/prompt-13.md) · [Test log](../../harness/stage1/stills/validation.txt)

This is the historical Prompt 13 protocol at 5c93cb2. See [R1](remediation-r1.md) for the current version and measurements.

The [recorded run](../../harness/stage1/stills/evidence/history.json) uses the generated [room](../../prototype/importer/room.fbx), SHA-256 `f47c9ebac52ed9cbe7e5631c69c463e1e753391967c4d48f65ff9f158d52ea15`. Both renders use the same [baseline](../../harness/stage1/stills/evidence/baseline.json) and [protected manifest](../../harness/stage1/stills/evidence/manifest.json). The reference is the validated import. Known FBX conversion losses remain in the [audit](../../harness/stage1/stills/evidence/audit.png).

| Interior input revision | Cycles CPU | Accepted to complete | Evaluated data | Evidence |
|---|---|---:|---|---|
| 10 · sage | 800 × 450, 12 samples | 19.94 s | [Capture](../../harness/stage1/stills/evidence/capture.json) | [PNG](../../harness/stage1/stills/evidence/still.png) · [Report](../../harness/stage1/stills/evidence/report.json) |
| 14 · clay | 1280 × 720, 32 samples | 177.49 s | [Capture](../../harness/stage1/stills/evidence/detail-capture.json) | [PNG](../../harness/stage1/stills/evidence/detail-still.png) · [Report](../../harness/stage1/stills/evidence/detail-report.json) |

Durations are differences between first and last job event times in one shared-host run with overlapping workloads. They cannot predict production latency or GPU cost. Both runs matched the expected geometry, camera and material inputs separately. Automated approvals exercise the UI only. Final delivery stays blocked.

![Clay diagnostic](../../harness/stage1/stills/evidence/detail-still.png)

## Reproduce and inspect

Run `bash harness/stage1/check.sh` with the [local dependencies](README.md). The [browser test](../../harness/stage1/browser.py) checks a denied fixture, imports Atrium 01, selects Interior, exercises dialogue, approves sage, renders, restarts, reverts, approves clay, renders the detail profile and restarts again. Inspect the [phone](../../harness/stage1/stills/evidence/phone-render.png), [running job](../../harness/stage1/stills/evidence/running.png), [detail result](../../harness/stage1/stills/evidence/detail.png) and [earlier revision](../../harness/stage1/stills/evidence/saved.png). Reset removes access to the old project through this session. The database retains its history.

Run `python -B -m harness.stage1.recovery` for the [phone cancellation and retry scenario](../../harness/stage1/recovery.py). It cancels a running Blender job and checks that the current image is withheld. It then deliberately leaves a new request queued on disk, restarts the service and retries through the browser. The second attempt must publish exactly once.

For an offline check at 5c93cb2 run `python -B -m harness.stage1.replay harness/stage1/stills/evidence`. [Replay](../../harness/stage1/replay.py) rebuilds the project and reruns the verifier against both captures. Each file has its own SHA-256. Job IDs, timestamps and PNG metadata can vary. The suite compares decoded RGB exactly on this build. Cross-platform equality is untested.

## Contract and partial traceability

The [source index](../requirements/requirements-traceability.csv) maps each FR below to its corresponding QA ID. Coverage is partial and local. No acceptance or release status changes.

| Source scope | Implementation and executable checks |
|---|---|
| RND-FR-001, RND-FR-002, RND-FR-003, RND-FR-008, RND-FR-011, GEO-FR-004, GEO-FR-006 | [Profiles, derived scene and independent checks](../../prototype/render/README.md) · [Mutation tests](../../prototype/render/test_render.py) |
| RND-FR-006, RND-FR-007, RND-FR-012, RND-FR-013, RND-FR-014 | [State machine](../../prototype/pipeline.py) · [Admission, interruption and cancellation tests](../../prototype/tests/test_pipeline.py) |
| VER-FR-001, VER-FR-002, VER-FR-008, VER-FR-009, VER-FR-010 | [Project transactions](../../prototype/project.py) · [Attempt and output faults](../../prototype/tests/test_output.py) |
| VER-FR-003, VER-FR-005, VER-FR-006, VER-FR-011 | [Local access](../../prototype/server.py) · [Gallery and history](../../prototype/web/index.html) · [Browser test](../../harness/stage1/browser.py) |

The local render request binds project, version, idempotency key, profile and view name. A render-job/1 ID hashes the request and lineage digest. Repeating the current identical request retrieves its state. Conflicting or superseded submissions fail. One job runs at a time. CPU work is capped at 29,491,200 pixel samples per attempt. The two CPU profiles exhaust the allowlist. GPU and Final requests have no capacity or fallback here.

QUEUED records ACCEPTED or RETRY, followed by PREPARING, RENDERING, VERIFYING and COMPLETE. Each attempt has its own digest. A stop commits CANCELLED if it wins the write race. A committed output wins against a late stop. A worker crash, timeout, interruption or unavailable verifier may allow one explicit retry from FAILED. Restart marks unfinished work interrupted. Only COMPLETE counts a result, once per job. Charges and GPU seconds are zero throughout. There is no billing integration.

The coordinator freezes the approved inputs and worker identities, rechecks them on execution and publication, and hands a copy to Blender. A separate verifier receives the coordinator's scene and expected attempt. A PNG alone cannot establish preservation. Any failed check withholds the still. A single transaction stores the PNG, capture and local-report/2 receipt and rechecks them before commit. Each named snapshot binds its camera, approval, source, baseline, material digest, settings, worker hashes and previous project output. The name is a label on the one locked camera. Reverting clears the current still while preserving the saved chain.
