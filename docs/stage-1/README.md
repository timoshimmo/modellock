# Stage 1 · Atrium 01

[Prompt 11](../../prompts/11-stage-1-flagship-technical-prototype.md) runs as a **single-user synthetic test**. The [architecture approval](../architecture/adr/ADR-015.md) covers this local prototype. The [R13 engineering hold](../stage-0/remediation-r13.md) remains recorded with nine failed criteria. The generated fixture, tint and CPU settings are engineering test controls. The approval event in the evidence was performed by browser automation. Separate human acceptance of these controls, production use and Stage 1 exit are pending.

**Current workflow** · [Stage 1 R6 controls and exit decision](remediation-r6.md) · [Prompt 13 rendering, verification and saved views](rendering.md) · [Prompt 12 conversation, approval lifecycle and test results](conversation.md)

The assistant uses a limited English grammar. Try “Paint Accent”, then “use clay”. With a missing target such as “Make that blue”, choose **Use Accent for blue** to draft the reply. Send it and check the proposed target and colour. An advice question can trigger a proposal. The inspector shows the object you are viewing. The proposal names the object that would change. Review the plan and reject any unintended edit. [Blind evaluation and limitations](../../harness/stage1/r6/README.md).

![Sage Accent test render](../../harness/stage1/r6/run/still.png)

## Try it locally

The tested Linux setup has Python 3.11+, libseccomp.so.2 and Debian Blender 4.3.2 at /usr/bin/blender with io_scene_fbx 5.12.5. Run from the repository root.

```sh
python -B -m prototype.server
```

Open the one-use address printed in the terminal on that computer. Keep the link private. Only loopback is served. The local session stands in for an account. Restarting opens the current project in ~/.modellock-r6. Use bb6e7e4 for ~/.modellock-r5. Use 7101eca for ~/.modellock-r4. Use c65561c for ~/.modellock-r3. Use bd9549c for ~/.modellock-r2. Use checkout bc7a515 for ~/.modellock-r1. The earlier ~/.modellock-stills store requires checkout 587bea9. Prompt 12 stores in ~/.modellock-dialogue require checkout 05ba752. Use `--directory` with a new private path for a separate workspace. Prompt 11 stores remain separate in ~/.modellock-demo. Use checkout 0bd8687 to inspect them. New project retains prior history locally. Only the active project appears in Saved views. All storage is local.

1. Choose **Load sample room** or select the exact [Atrium 01 FBX](../../prototype/importer/room.fbx). No other model is eligible. Never select customer files.
2. Expand the import audit to inspect the classification, losses and eligibility. Orbit or pick an object to see its FBX identity, placement and protected facts. Selection is inspection-only. Select Interior. Mesh inspection uses simplified shading. Moving the inspection view leaves the rendering camera unchanged.
3. Ask about the scene or request “Make Accent sage”. A colour alone prompts for the target. Inspect the proposed colour, target and baseline. Reject or approve explicitly. The local planner uses printable ASCII English and the right apostrophe, with offline refusal guidance. It cannot run arbitrary instructions.
4. Keep the saved view name Interior. Render Preview and inspect the separate geometry, camera and appearance results and the lineage report. You can cancel active work and retry eligible failures.
5. Revert appearance to restore the baseline and clear the current still. Request “Make Accent clay”, approve, select Detail and render again. Open both images and their reports under Saved views. Restarting preserves these revisions. Use Ctrl+C to stop.

## Implementation and evidence

| Prompt steps and source references | Implementation | Executable evidence |
|---|---|---|
| 1–4 · ING-FR-001, ING-FR-002, ING-FR-003, ING-FR-005 | [Loopback session](../../prototype/server.py), [limited launchers](../../prototype/jobs.py), [real FBX adapter](../../prototype/importer/README.md) | [Importer tests](../../prototype/importer/test_room.py), [denied R7 fixture](../../harness/stage1/r6/run/blocked.png) |
| 5–9 · ING-FR-006, SCN-FR-001, GEO-FR-001, GEO-FR-002 | [Project store](../../prototype/project.py), immutable room/1 candidate, world metres Z-up, protected identities, hierarchy, faces, positions and camera | [Baseline](../../harness/stage1/r6/run/baseline.json), [manifest](../../harness/stage1/r6/run/manifest.json), [audit](../../harness/stage1/r6/run/audit.png) |
| 10–11 · SCN-FR-003, SCN-FR-005, SCN-FR-007 | [Provisional responsive viewer](../../prototype/web/index.html) with depth-buffer picking and explicit camera selection | [Browser scenario](../../harness/stage1/browser.py), [phone](../../harness/stage1/r6/run/phone.png) |
| 12–15 · AI-FR-004, AI-FR-005, AI-FR-006, AI-FR-013, GEO-FR-007 | [Grounding, policy and executor](../../prototype/project.py) validate a single versioned colour change. Stale and duplicate submissions are refused. | [Policy tests](../../prototype/tests/test_project.py), [event history](../../harness/stage1/r6/run/history.json) |
| 16–18 · RND-FR-001, RND-FR-008, GEO-FR-004, GEO-FR-008, VER-FR-008 | [Cycles and verification](../../prototype/render/README.md), [mutation tests](../../prototype/render/test_render.py) | [Evaluated capture](../../harness/stage1/r6/run/capture.json), [report](../../harness/stage1/r6/run/report.json), [laptop](../../harness/stage1/r6/run/laptop.png), [phone](../../harness/stage1/r6/run/phone-render.png) |

These are partial implementation links to the [source index](../requirements/requirements-traceability.csv). No PRD test is promoted to accepted. The [replay](../../harness/stage1/replay.py) checks each referenced requirement and QA ID pair, reconstructs the event history and verifies the stored image against the capture.

## Results and limits

The imported room has 79 mesh objects, 68 parent links, 2,948 triangles and one perspective camera. FBX dropped the active camera selection. The operator explicitly selects Interior against the imported candidate. The [measured vertex, pose and clip changes](../../prototype/importer/observations.json) preclude a source fidelity claim. The earlier R7-FX02-relative-1 file is an exact denied control. Its recorded losses and incomplete dependencies preclude use, even with camera selection. Unknown bytes are rejected before Blender. No IFC, licensed route, general upload or companion support is enabled.

The sage test changed only Accent. Geometry, camera and appearance matched their expected evaluated inputs for this still. The report binds the source, baseline, operation, profile, scripts, capture and PNG hashes. The verifier checks the trusted worker's dependency graph and image structure. It also requires the decoded RGB digest for the approved colour and profile. It cannot attest to ray-tracer internals. All processes share one filesystem and trust domain. Preview lighting is uncalibrated and the profile has no Final approval.

Run `bash harness/stage1/r6/control.sh` for the historical comparison and `bash harness/stage1/check.sh` from the root with the above dependencies plus Python cryptography (tested with 50.0.0), Playwright, Pillow and /usr/bin/chromium. The tests use temporary stores, including a restart and rollback. Render metadata contains timing information, so the fresh comparison uses decoded RGB and separately checks each file against its own local report. See the [engineering review](../../harness/code_review/prompt-11.md). See the [Prompt 13 review](../../harness/code_review/prompt-13.md). See the [Prompt 14 retest](remediation-r6.md) before any work on Stage 2. The [Prompt 12 review](../../harness/code_review/prompt-12.md) records approval and recovery checks. External isolation, licensed validation, provider terms and G0–G3 evidence remain open.
