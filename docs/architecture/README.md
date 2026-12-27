# MODELLOCK architecture review

**Prompt 03 · 27 December 2026 · 14 proposed decisions · No production selections**

Start with one modular Python application for project decisions and transactions. Isolate untrusted parsing, expensive rendering and independent verification in separate workers. Keep the authoritative state in immutable scene versions and server records. A viewer, model response or renderer cannot decide whether a design was preserved.

The main feasibility question is whether the system can prove what the cloud renderer actually consumed. If an adapter cannot expose the evaluated scene and camera bound to the delivered still, the team cannot claim verified preservation for that path, even when the image looks correct. Test this before investing in production UI or fleet scale.

[Architecture diagrams](views.md) · [Shared contract proposal](contracts.md) · [Founder decisions](founder-decisions.md) · [Release gates](../governance/release-gates.md)

## Scope and evidence

Baseline cdd9592 contains 83 Markdown documents, 15 CSV registers, 16 DOCX files and one ZIP. There is no application stack, build, manifest, executable test suite or previous ADR to migrate. The [source register](../governance/source-document-register.csv), [module dependencies](../requirements/dependency-map.md), [traceability matrix](../requirements/requirements-traceability.csv) and [audit reconciliation](../governance/audit-reconciliation.md) establish requirements and open questions. Master v1.3 §§5–10, A5–A10 and A13 govern shared boundaries. Module PRDs 001–012 v1.3 and design PRD-013 v1.1 supply feature detail.

The comparison is qualitative. A proposal date records this review only. Recommendations assume a small Python-experienced team, uncertain workload and a need for replaceable native adapters. No runtime performance, security review, price, licence or provider availability has been verified. Each proposal identifies how to test or reverse it.

## Engineering decision index

| ADR | Candidate to evaluate first | What could change the recommendation |
|---|---|---|
| [001 · Trust](adr/ADR-001.md) | Project authority, scoped tasks and independent result checks | Shared infrastructure fails tenant or revocation tests |
| [002 · Application](adr/ADR-002.md) | Modular Python core, FastAPI adapter, durable outbox | Django reduces effort or measured workloads justify a service split |
| [003 · Workspace](adr/ADR-003.md) | TypeScript and WebGL, evaluate Next.js against a static client | Device, accessibility, caching or deployment evidence favours a different shell |
| [004 · Upload](adr/ADR-004.md) | Quarantine and disposable inspection before parsing | Direct grants cannot meet revocation or integrity requirements |
| [005 · Interchange](adr/ADR-005.md) | Compare IfcOpenShell and format-specific FBX readers with reference conversions | Route-specific losses, native packaging or licence terms |
| [006 · Scene](adr/ADR-006.md) | Internal typed snapshot, optional OpenUSD projection | Round trips lose identity or maintaining readers outweighs benefits |
| [007 · Versions](adr/ADR-007.md) | Sealed source and protected baseline with reversible overlays | Replay cost or rollback fidelity requires more checkpoints |
| [008 · Assurance](adr/ADR-008.md) | Independent comparisons before and after rendering | Missing observation of evaluated inputs disqualifies the assurance path |
| [009 · AI](adr/ADR-009.md) | Read-only grounding, typed proposal, explicit approval and deterministic execution | Uncalibrated targeting requires manual selection or structured forms |
| [010 · Rendering](adr/ADR-010.md) | Compare Cycles and LuxCoreRender on identical scenes, start with durable polling | Visual fidelity, hardware support, contention or cost disqualifies a candidate |
| [011 · Storage](adr/ADR-011.md) | PostgreSQL metadata and private versioned S3-compatible objects | Restore, reconciliation or residency requirements fail |
| [012 · Contracts](adr/ADR-012.md) | Versioned JSON Schema, OpenAPI and AsyncAPI, binary assets by reference | Precision loss or excessive validation cost |
| [013 · Operations](adr/ADR-013.md) | Separate protected audit, operational telemetry, analytics and usage | Sink lag or isolation requires independent infrastructure |
| [014 · Deployment](adr/ADR-014.md) | Regional worker pools, compare AWS G6 and Google Cloud G2 after approval | Region, price, quota, reliability or approved GPU profile |

## Implementation dependencies

Arrows show prerequisites for integrating a capability. Each numbered node refers to the corresponding ADR. Synthetic experiments may use doubles on either side of an unfinished contract. Architecture dependencies are separate from release approvals.

```mermaid
flowchart TD
  A01["001 Trust"] --> A02["002 Modules"]
  A01 --> A12["012 Contracts"]
  A02 --> A11["011 Storage"]
  A12 --> A11
  A12 --> A06["006 Scene types"]
  A11 --> A04["004 Intake"]
  A04 --> A05["005 Adapters"]
  A06 --> A05
  A05 --> A07["007 Baselines and versions"]
  A07 --> A08["008 Verification"]
  A07 --> A09["009 Proposals and execution"]
  A07 --> A03["003 Workspace"]
  A11 --> A13["013 Audit and usage"]
  A13 --> A09
  A13 --> A14["014 Deployment"]
  A14 --> A10["010 Cloud rendering"]
  A08 --> A10
  A03 --> Slice["Controlled Mode A integration"]
  A09 --> Slice
  A10 --> Slice
```

Start with an isolated single-occurrence material change in a synthetic scene. Prove the same geometry, camera, asset and revision references survive import, approval, rendering, comparison and restore. Repeat with deliberately altered geometry, swapped cameras, missing textures, expired grants and duplicate callbacks. This narrow experiment cannot establish Phase 1 compatibility. G0 still needs all nine application families and every available IFC/FBX route, with unavailable routes documented separately.

## Critical handoff questions

| Blocking finding | Evidence to bring to independent review | ADRs |
|---|---|---|
| AUD-C-01 | Labelled mutations, protected properties and signed numeric route profiles | 006–008 |
| AUD-C-02 | Loss matrix, downgrade decisions, registry expiry and exact build evidence | 004, 005, 008 |
| AUD-C-03 | Typed scene schema, coordinate round trips, identity and migration tests | 006, 007, 012 |
| AUD-C-04 | Machine-readable payloads, state crosswalk and replay, permission and retry tests | 002, 009, 011–013 |
| AUD-C-05 | Threat model, scoped access, deletion receipts, region and processor approvals | 001, 004, 009, 011, 013, 014 |
| AUD-C-06 | Independent quality rubric, comparable engines, cost per accepted still and latency distributions | 008, 010, 014 |

Use the [blocker register](../governance/blocker-register.csv) for the individual decision packets. No status changes follow from these ADRs. Record experiment results with the [evidence template](../../templates/test-run-evidence-template.md). Review against the [approval matrix](../governance/approval-matrix.md) before changing a record to Approved. Include decision date, named signatories, scope, evidence, limitations and supersession links. Keep provider transmission, paid infrastructure, production handoff and customer-file processing on hold.
