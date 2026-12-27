# Prompt 19 — Stage 2: Materials, Rendering Queue, Verification and Outputs

Act as PBR/Materials Lead, Rendering Pipeline Lead, GPU/Worker Engineer, Geometry Assurance Lead, Backend Engineer and QA Lead.

## Implement PRD-007, PRD-008 and PRD-009
1. Implement only the approved PBR material subset and property ranges.
2. Preserve source material/texture state by default; represent approved changes as separate reversible overrides.
3. Support safe texture asset handling, UV/scale inspection, normal/roughness/metallic maps and explicit warnings for missing/unsupported assets.
4. Implement material workflows: preserve, enhance, complete or replace only where supported and approved. Show affected targets and preview.
5. Implement lighting/environment changes as controlled, versioned operations; preserve source information.
6. Implement renderer adapter and quality-profile contract approved after benchmark.
7. Prepare scene/camera/version/profile; estimate usage only when reliable; reserve entitlement; enqueue cloud GPU job.
8. Implement queue state, progress, logs, cancellation, retry, capacity/backpressure and worker interruption handling.
9. Ensure retry/cancel races do not produce duplicate final output or double-charge usage.
10. Record renderer version, build, scene version, profile, hardware class, camera, colour management, samples, denoiser, output settings, cost and timestamps.
11. Run geometry, camera and appearance QA separately. Do not mark an output verified if required checks are missing or inconclusive.
12. Store output formats, metadata, colour profile, signed-link expiry, access audit, version retention and deletion behaviour according to approved policies.
13. Generate verification reports with baseline/source identity, overrides, operations/approvals, render lineage, separate verification dimensions, warnings, unsupported routes and verifier/profile versions.
14. Support saved views and revisions. Restoring a prior state creates a new derived version; it never rewrites immutable history.

## Acceptance
Demonstrate repeatable preview/final still renders on the approved route matrix. Benchmark quality and cost. Test queue saturation, memory failure, worker interruption, cancellation at each phase, output corruption, verifier outage and link expiry. Public/customer-facing statements must match the actual validation evidence.
