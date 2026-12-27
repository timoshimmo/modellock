# Prompt 13 — Stage 1: Integrate Rendering, Verification and Deliverable Lineage

Act as Rendering Pipeline Lead, Geometry Assurance Lead, Backend Orchestration Engineer and QA Lead.

## Objective
Complete and repeatedly demonstrate the model-to-still-image vertical slice on controlled fixtures.

## Tasks
1. Establish versioned render job schema and states, including accepted, queued, preparing, rendering, verifying, completed, failed, cancelled and retry states according to approved status vocabulary.
2. Define idempotency, job correlation, retries, cancellation races, worker interruption, capacity exhaustion and no-double-charge usage semantics.
3. Prepare a camera-specific derived render scene from the canonical scene and approved overrides without changing the immutable source baseline.
4. Submit preview/final still render to the selected prototype renderer/worker.
5. Record scene, camera, operation, material, renderer, quality profile, colour management, worker and verifier versions.
6. Run geometry verification on scene data; run camera integrity separately; run appearance assessment separately.
7. Do not treat successful image generation as proof of geometry preservation.
8. Store render artefact, content hash, metadata, lineage and report securely.
9. Test cancellation during preparation, rendering and verification; worker crash/retry; GPU capacity unavailable; partial files; stale scene; output corruption; unsupported feature; verifier unavailable.
10. Demonstrate saved view and revision lineage for at least two outputs.

## Acceptance demonstration
A reviewer must be able to select the source fixture, inspect import audit, see baseline ID, approve a safe appearance change, render a still, inspect distinct verification results and retrieve the complete lineage report. The same run must be reproducible within the limits documented for the renderer.

Provide actual logs, test IDs, fixture hashes, images and verification artefacts. Any unverified result must remain clearly unverified. Do not claim production renderer selection until the benchmark gate approves it.
