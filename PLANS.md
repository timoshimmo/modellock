# MODELLOCK staged engineering plan

**Current decision** — [Stage 1 R3 · Prompt 14 retest](docs/stage-1/remediation-r3.md) recommends holding Stage 2 pending remediation, independent retest and human approval. The Stage 0 engineering hold remains recorded.

This plan mirrors the four release stages in the Master PRD. Treat it as a sequencing guide, not evidence of completion. Each prompt in `prompts/` is a bounded task entry point.

## Stage 0 — Compatibility and rendering feasibility
1. Repository, PRD and existing implementation discovery.
2. Reconcile audit findings with v1.3; create blocker register.
3. Evaluate architecture candidates and approve foundational ADRs.
4. Conduct brand/UX discovery and provisional prototype; obtain visual approvals before production UI.
5. Establish fixtures/test corpus for nine source applications and available IFC/FBX export routes.
6. Prototype import adapters, canonical scene, identity/coordinate contract and baseline.
7. Prototype geometry comparison/tolerance profiles with positive/negative fixtures.
8. Benchmark Cycles and at least one alternative renderer, quality profiles and GPU cost/latency.
9. Independent Stage 0 gate review; human approves Stage 1 entry.

## Stage 1 — Flagship technical prototype
1. Build one controlled vertical slice for the approved test routes.
2. Upload, import, audit, immutable snapshot, protected manifest and 3D inspection.
3. Grounded AI read/propose workflow with strict schema, deterministic policy, approval and reversible executor.
4. Preview/final still rendering, geometry/camera/appearance verification and lineage report.
5. Independent Stage 1 gate review; human approves Stage 2 entry.

## Stage 2 — Commercial pilot MVP
1. Identity, individual projects, persistence, tenant isolation and security/privacy controls.
2. Production ingestion, route registry and evidence publication workflow.
3. Responsive workspace and approved brand/design system.
4. Conversation, operation approval, execution, stale-plan rejection and rollback.
5. Materials/lighting, renderer adapter, cloud GPU queue, progress/cancel/retry and output delivery.
6. Version history, reports, downloads, entitlements, usage ledger, admin/analytics and operations.
7. Independent integration, security, usability, compatibility and pilot readiness gate.

## Stage 3 — Evidence-led expansion
Prioritize broader formats, advanced materials, richer lighting, object-level editing, native integrations, studio/team features and additional render engines only when Stage 2 customer usage, quality, willingness-to-pay, retention, compatibility and economics justify them.

## Working conventions
- For multi-hour or cross-module tasks create an execution plan in `harness/build/` and record discoveries in `harness/context/`.
- `harness/build-log.md` records completed work and evidence; `docs/governance/blocker-register.csv` records unresolved blockers.
- Use separate branches/worktrees for genuinely parallel work. Avoid simultaneous edits to core schemas/contracts.
- Commit meaningful checkpoints after review. Cloud task workspaces are isolated; commit important work before starting a new Codex task or workspace.
