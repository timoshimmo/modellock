# Stage 1 · Flagship technical prototype

**Active task on 31 December 2026** — [Prompt 11](../../prompts/11-stage-1-flagship-technical-prototype.md), entry planning. The user directed the prompt sequence to advance after R13. The [Prompt 10 engineering assessment](../stage-0/remediation-r13.md) at 4979741 remains HOLD with five bounded passes and nine failures. Advancing the work plan leaves those results and the [approval matrix](../governance/approval-matrix.md) intact.

## Entry record

| Prompt 11 condition | Disposition |
|---|---|
| Stage 0 review recorded | Recorded in R13. Failures 02–04 and 09–14 remain open with the owners and next experiments in that review. |
| Human-approved prototype architecture | Pending. Proposed [modular Python application](../architecture/README.md) with separate import, render and verification workers for synthetic local use. |
| Named route and fixture | Candidate R07-FBX, Blender 4.3.2, io_scene_fbx 5.12.5, binary 7400, [R7-FX02-relative-1](../../harness/r7/fixtures.csv). Human fixture and renderer approval pending. |
| Provisional assumptions | [Observed drift and camera selection loss](../../harness/r7/fbx/README.md) make this a negative control. Do not infer a locked camera, approve a tolerance or promote the route from this run. |
| Data boundary | Repository-generated fixtures only. No customer uploads, Revit access, external services, GPU spending or release. |

## First implementation checkpoint

1. BIM and Backend bind a test project to fixture bytes and companion digests. Reject missing dependencies or mismatched identity before import. Preserve the source and audit.
2. Scene and Geometry persist the candidate scene separately from an accepted immutable baseline. Expose hierarchy, camera inventory and reasons for ineligibility to the viewer. For this fixture, QA must observe a blocked render with no automatic camera fallback.
3. Require a separately approved positive fixture with verified camera and geometry evidence before demonstrating an appearance change. A structured proposal requires deterministic policy checks, explicit user approval, a reversible override and a versioned still. Keep geometry, camera and appearance outcomes separate.

Track SCN-FR-001, GEO-FR-004, RND-FR-002 and VER-FR-009 against the [requirements index](../requirements/requirements-traceability.csv). Keep implementation and acceptance evidence pending. Follow with [operation approval](../../prompts/12-stage-1-ai-plan-and-approval-workflow.md), [render verification](../../prompts/13-stage-1-render-verify-end-to-end.md) and [independent exit review](../../prompts/14-stage-1-exit-review.md).
