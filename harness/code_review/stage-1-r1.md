# R1 independent review and retest

[Decision matrix](../../docs/stage-1/remediation-r1.md) · [Plan](../build/stage-1-remediation-r1.md) · [Logs](../stage1/r1/validation.txt)

Baseline 587bea9. The approved boundary stays local and synthetic. Six specialist reviewers challenged staged changes. They shared a machine and no human approver participated. The integration run used a clean archive with the same final product files. The earlier [Prompt 14 evidence](../stage1/exit/validation.txt) and counterexamples remain reproducible at 587bea9.

## Review findings

- **Geometry.** [An independent read of the FBX](../stage1/r1/geometry.py) recovered 80 model IDs, 79 meshes, 68 parent links and 19 materials. All 1,632 transformed vertices matched the candidate at the tested binary32 precision. The room has 1,190 polygons and 2,948 triangles. Two controls, sixteen isolated changes, two combined changes and two incomplete captures exercise exact comparison. No population error rates or approved tolerances follow from these samples.
- **Interoperability.** A separate binary inspection confirmed the same hierarchy, assignments, scale and absence of media and lights. The prescribed file is 216,396 bytes, SHA-256 `f47c9ebac52ed9cbe7e5631c69c463e1e753391967c4d48f65ff9f158d52ea15`. Active selection was lost. The camera inventory still omits the raw lens and film metadata. The [classification controls](../../prototype/importer/test_inventory.py) cover hypothetical asset states only.
- **AI and security.** Two disposable local sessions denied uncredentialed and wrong-session reads. Cross-project and reset IDs were unavailable. Shared source IDs returned only local records. This exercise used archived captures and the real verifier. The reviewer found that a clarification turn could be omitted and that an expired plan could revive on a clock reversal. The report now binds ordered turn IDs, including clarification, and observed expirations persist. The grammar evaluation covers 80 labelled cases. The service-level loop excludes ten context cases. Provider change and third-party security approval remain open.
- **Rendering.** A simulated worker returned a solid black frame with its own matching digest. The new guard withheld it. The reviewer also got an early build to accept the same gradient on every row. The revised [pixel guard](../../prototype/render/README.md) withholds this case and preserves an invalid PNG reason. The renderer can still produce incorrect yet varied content. Keep Final disabled.
- **Frontend.** The [Chromium exercise](../stage1/r1/ux.py) checks phone touch emulation and laptop keyboard selection, the audit, protected facts, timeline, flag labels, saved receipts and focus return. It substitutes corrupt responses, checks that current and saved results are withheld, and restores the valid receipt on refresh. BDS-QA-003/004/009 are partial. Physical devices, assistive technology and cross-browser approval remain outstanding.
- **QA.** The reviewer verified that event sequence advances independently of decreasing timestamps, including capacity loss, retry, stale cancellation and a successful simulated render. The first expiry fix covered a denied approval only. QA reproduced expiry during a read followed by restart and clock reversal. The final guard also records an observed expiry at read time. Arbitrary host clock manipulation or time passing between observations remains outside the local trust model. Invalid admission timestamps and missing nested plan, camera and renderer links now have explicit denials.

## Contracts and recovery

A project accepts one import. The import ID binds its project and immutable baseline. The local-report/3 ID hashes the full receipt without its own ID. Each report indexes 15 direct identities and all contributing conversation turns. An authenticated GET to `/lineage/{id}.json` resolves matching reports in the active project with forward links. Missing required fields cause INCOMPLETE_LINEAGE with field names. Missing blobs or inconsistent reconstructed records can still return generic integrity errors. There is no external signing authority.

The coordinator orders render-job/2 events by sequence and retains original wall timestamps. A temporary capacity denial after acceptance permits a single explicit retry once capacity returns. Admission still refuses work it cannot fit. A failed, cancelled or interrupted job cannot publish an image. Expiry receipts use a separate local append-only table, leaving the project version untouched.

## Reproduce

Use the [local dependencies](../../docs/stage-1/README.md) on Linux and provide ML06_DEPS for the earlier lab suites. The checks below cover the fresh browser run, replay, recovery, independent geometry and UX probes, review crosswalk, earlier tests and manifest integrity. The review log groups the same checks by execution. A development run was stopped after its preview to correct a test that counted 14 direct references instead of 15. Subsequent clean runs use all 15.

~~~sh
bash harness/stage1/check.sh
bash harness/stage1/exit/regression.sh
python -B -m harness.stage1.replay harness/stage1/r1/run
python -B -m harness.stage1.r1.geometry harness/stage1/r1/run
python -B -m harness.stage1.r1.ux
python -B -m harness.stage1.r1.check
sha256sum --quiet -c harness/stage1/r1/evidence.sha256
~~~
