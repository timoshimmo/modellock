# Prompt 03 — System Architecture and Architecture Decision Records

Act as Principal Software Architect with specialist input from Backend, Frontend/3D Workspace, BIM Interoperability, Canonical Scene, Geometry Assurance, AI, Materials/Graphics, Rendering/GPU, Data, Security and SRE agents.

## First inspect
- Existing repository architecture and dependencies.
- All requirements affecting system boundaries.
- The blocker and audit-reconciliation registers.
- Existing architecture documents and technical decisions.

## Evaluate, do not assume
The PRD lists candidates, not final selections. Evaluate as appropriate:
- Frontend: Next.js, TypeScript and WebGL-based viewer or a justified alternative.
- Backend: Python-first services; FastAPI is a candidate, not automatically approved.
- IFC: IfcOpenShell/Bonsai or other parser/adapter options.
- FBX: FBX SDK or validated alternatives, including licensing implications.
- Canonical scene: internal scene graph, OpenUSD or hybrid.
- Renderer: Blender Cycles proof-of-concept plus at least one alternative.
- Persistence: PostgreSQL and object storage candidates.
- Jobs: Redis/background workers or justified alternative.
- Cloud GPU: evaluate provider and operational envelope.
- AI: model/provider-agnostic orchestration.

## Required architecture decisions
1. System context and trust boundaries.
2. Application/container/service architecture; avoid premature microservices.
3. Client/server responsibilities and authoritative state.
4. Upload and parser isolation boundary.
5. IFC/FBX adapter architecture.
6. Canonical scene contract and identity lifecycle.
7. Source immutability, baseline, manifest and version model.
8. Geometry verifier boundary and proof/evidence model.
9. AI proposal, policy, approval and deterministic execution boundary.
10. Renderer adapter, render worker, GPU queue and output pipeline.
11. Storage, retention, deletion and project isolation.
12. API/event contract and status/error vocabularies.
13. Observability, analytics and audit events.
14. Deployment topology and cost-control strategy.

## For each major decision
Create an ADR containing context, constraints, candidate options, comparison criteria, evidence/POC needed, recommendation, trade-offs, security/licensing impact, cost/operational impact, reversibility, approver and status. Label untested assumptions clearly.

## Hard architectural rules
- The canonical scene, baseline, geometry verifier, AI executor and renderer must share agreed typed contracts.
- AI never directly mutates the canonical source or bypasses deterministic policy.
- Original source and baseline are immutable.
- Derived approved visual overrides are versioned/reversible.
- Geometry, camera and appearance verification remain separate dimensions.
- Final render is cloud-authoritative.
- No live customer files until required security/privacy approvals are signed.

Produce diagrams (system context, container/component, data flow, trust boundaries and principal sequences) and an implementation dependency graph. Do not commit to production technology before required POCs and approvals. Present founder-facing decisions separately from engineering decisions.
