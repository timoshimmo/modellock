# Prompt 14 · Independent review record

[Recommendation and criterion owners](../../docs/stage-1/exit-review.md) · [Plan](../build/stage-1-prompt-14.md) · [Evidence](../stage1/exit/validation.txt)

Run P14-20270101 · Linux x86_64, Python 3.12.14, Chromium 156.0.8078.79, Blender 4.3.2 with io_scene_fbx 5.12.5. The integration run used a clean Git archive of 5c93cb2. The additional probes ran against that same application with review scripts added. All tests used synthetic inputs. Six separate Codex reviewers independently inspected the artefacts and challenged the implementation. They shared a host and source tree. No independent host administrator, licensed operator or human approver participated.

## Evidence and dissent

- **Interoperability.** The 216,396-byte [Atrium 01 FBX](../../prototype/importer/room.fbx), binary 7400, has SHA-256 `f47c9ebac52ed9cbe7e5631c69c463e1e753391967c4d48f65ff9f158d52ea15`. The adapter checks this exact input and imports 2,948 triangles. The [source observations](../../prototype/importer/observations.json) and active camera loss preclude an authoring-fidelity claim. The upload record contains source and baseline hashes. The UI shows generic warnings. The source-state inventory required by MAT-QA-001/002 and ING-QA-006 cannot be reconstructed from those warnings.
- **Geometry.** [Independent recomputation](../stage1/exit/geometry.py) matched the protected signatures and rollback. Two intact controls matched. Moving a vertex by 1 mm, reversing face winding, changing a parent, moving a clip plane and altering roughness each affected only the expected dimension in both profiles. These are subsets of GEO-T-002 and GEO-QA-102. A digest covers the mesh, but an auditor cannot read bounds, material boundaries or reasons for absent fields from it.
- **AI and security.** The planner cannot grant permission. [Independent receipt reconstruction](../stage1/exit/lineage.py) linked prompts, plans, scene hashes, nine worker identities, jobs, captures and PNGs. Sage used input version 8, approval at 9 and applied version 10. Rollback restored the imported hash at 12. Clay used versions 12, 13 and 14. Automation represented the local owner. The only learned component supplies refusal guidance. The [evaluation](../stage1/ai/eval/metrics.json) rejected 192 invalid plans. AI-QA-101 through AI-QA-105 remain partial, including independent confidence evaluation and a changed-model run. The loopback session does not establish multi-account isolation.
- **Rendering.** Both original PNGs vary in all three channels. The [fault probe](../stage1/exit/appearance.py) substituted an all-black RGB buffer of the correct dimensions in memory. Its digest conflicted with the recorded capture and was rejected. When the simulated faulty worker recorded its own blank result, all three evaluated-input checks matched. No stored file or delivery permission changed. The reviewer accepted local scene comparisons. The board failed criterion 11 because failed dimensions disappear from the record. Image-quality assurance also remains unproven.
- **Frontend UX.** The [browser probe](../stage1/exit/ux.py) confirmed tap and pointer selection, keyboard navigation, focus return, unchanged model state and the displayed audit IDs and report payload. A corrupted preview response was hidden and announced. Both layouts still showed three “Matched” labels for the stored checks. Label the archived result independently of current preview availability. Selection is inspection-only. This is a qualified UX demonstration for BDS-QA-003/004/009. Physical devices and assistive technology were NOT_RUN.
- **QA.** Normal cancellation, retry and restart succeeded. [Fault injection](../stage1/exit/recovery.py) moved only the mocked timestamp generator backwards. The job stayed queued until clock recovery. A lost capacity budget then caused terminal failure with no same-job retry. RND-QA-006/014 still need temporary resource scarcity tests. All these failures withheld output. The UI must keep an approved scene result distinct from a failed still.

The source IDs anchor partial evidence. Stage 1 does not complete the full PRD test inventory. In particular GEO-QA-101 through GEO-QA-105, RND-QA-105 and AI-QA-101 through AI-QA-105 have no new acceptance decisions. Detector probes deliberately reproduce the reviewed defects. A successful probe run means that the observation was reproduced. Reassess the expected result when a defect is fixed.

## Repeat the review

Use the [prototype dependencies](../../docs/stage-1/README.md) and set ML06_DEPS to the Lab 06 Python dependencies. Run from the repository root. The full suite performs fresh CPU rendering. The probes inspect the Prompt 13 controls. The [new archive](../stage1/exit/run/history.json) stores the independent run, including both PNGs, capture data and receipts. PNG metadata and job IDs vary between runs. The final checker validates the committed review record. Preserve new logs separately for comparison.

~~~sh
bash harness/stage1/check.sh
python -B -m harness.stage1.recovery
bash harness/stage1/exit/regression.sh
bash harness/stage1/exit/probes.sh
python -B -m harness.stage1.replay harness/stage1/exit/run
python -B -m harness.stage1.exit.check
sha256sum --quiet -c harness/stage1/exit/evidence.sha256
~~~

The first supplemental R13 review invocation by file path failed to resolve the harness package. The regression script invokes it as a module and reran the full supplemental checks. No historical threshold or manifest was changed. The inherited Stage 1 HOLD message belongs to the earlier Stage 0 review. The current recommendation addresses Stage 2.
