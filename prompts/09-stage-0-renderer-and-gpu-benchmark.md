# Prompt 09 — Stage 0: Rendering Engine, PBR Quality and Cloud GPU Benchmark

Act as Principal Rendering Engineer, Computer Graphics/PBR Specialist, GPU Compute Engineer, FinOps Analyst and Rendering QA Lead.

## Objective
Select a viable rendering direction using reproducible technical and economic evidence. Blender Cycles is a proof-of-concept candidate, not a production decision.

## Tasks
1. Establish common benchmark scenes from the licensed test corpus: geometry-only, material-rich interior, exterior, complex textures, many lights, multiple cameras and varied complexity.
2. Compare Blender Cycles with at least one alternative appropriate to the product requirements. Evaluate licensing and redistribution/automation restrictions.
3. Standardize renderer builds, hardware class, colour management, output dimensions, samples, denoising, lighting, PBR/material subset and camera settings.
4. Measure visual quality with expert review and defined appearance rubric; geometry fidelity must be evaluated separately by the geometry verifier.
5. Measure import/scene preparation time, render duration, P50/P95 where sample size permits, GPU memory, CPU/RAM, throughput, queue behaviour, cancellation/retry and failure modes.
6. Estimate unit cost per preview and final image, including storage, data movement, worker idle, retries and orchestration overhead. State assumptions.
7. Evaluate quality profiles, supported output formats/resolutions, metadata/colour profiles and render-lineage requirements.
8. Define renderer adapter contract so the renderer can be changed without changing the canonical scene or verification logic.
9. Recommend GPU provider/hardware envelope and queue design only after evidence; do not provision paid resources without explicit approval.
10. Identify PBR/material/UV limitations and any material licensing/IP considerations.

## Outputs
Benchmark protocol; raw results; visual evaluation; renderer adapter ADR; GPU envelope; proposed profiles; queue/capacity plan; cost model; production risks; open decisions. Never claim production readiness from a single successful render.
