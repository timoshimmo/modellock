# PRD dependency map

Read each row from module to dependency. References describe integration obligations, not a build order. Master v1.3 governs shared decisions, PRDs 001–012 v1.3 govern feature behaviour and PRD-013 v1.1 governs design. See the [module index](capability-map.md#module-index) for source links.

## What must agree across modules

- **Import and evidence.** PRDs 002 and 003 need each other’s provenance and route records. Keep the application, exporter, schema, importer build and validation profile together. Master A5 binds submission to an attempt and correlation ID. PRD-005 distinguishes fidelity of import from subsequent integrity checks.
- **Protected state.** PRDs 004–007 share object IDs, source revision, baseline and policy. A plan for an old revision cannot safely authorize a new change. Preserve the approval and version history in 009. See Master A6 and A13.4.
- **Job and cost.** Join the estimate, render attempt and ledger disposition in 010 and 008 to the version, image and report in 009. A retry needs explicit idempotency and settlement rules. Payment processing depends on a separate decision under Master A1.
- **Access and support.** Project ownership in 001, limited diagnostics in 011 and purpose, access and retention policy in 012 constrain every service. An internal role alone does not grant project access. See Master A13.3.

## Declared dependencies and open handoff conditions

Each module supplies its dependencies in §10 and release blockers in D5. A provider dependency does not establish a vendor selection. Check A5 of the individual PRD for additional handoff decisions.

| Module | Dependencies | Release blockers |
| --- | --- | --- |
| [PRD-001](../product-source/MODELLOCK-PRD-001_v1.3.docx) | PRD-012 security/retention<br>Managed identity provider<br>Project ownership model | Identity provider/session policy; canonical role scopes; project concurrency/conflict policy; export/deletion policy alignment with PRD-012. |
| [PRD-002](../product-source/MODELLOCK-PRD-002_v1.3.docx) | PRD-001 project ownership<br>PRD-003 registry<br>PRD-004 canonical scene<br>PRD-012 secure storage<br>Validated IFC/FBX adapters | IFC/FBX allowlist; upload/archive limits; upload protocol; parser isolation configuration; import criticality/eligibility matrix. |
| [PRD-003](../product-source/MODELLOCK-PRD-003_v1.3.docx) | PRD-002 provenance<br>PRD-005 validation dimensions<br>PRD-011 administration<br>PRD-012 access/retention | Pass thresholds per profile; publication freshness/expiry; reviewer role separation; public evidence redaction and source-file permission rules. |
| [PRD-004](../product-source/MODELLOCK-PRD-004_v1.3.docx) | PRD-002 import<br>PRD-005 manifest<br>PRD-006 AI context<br>PRD-008 renderer adapter<br>UX design system | Canonical scene schema; coordinate/unit/origin convention; stable object identity mapping; supported scene/variant subset; browser/device matrix. |
| [PRD-005](../product-source/MODELLOCK-PRD-005_v1.3.docx) | PRD-002 importer<br>PRD-003 validation profiles<br>PRD-004 stable IDs<br>PRD-006 operation plans<br>PRD-007 safeguards<br>PRD-009 lineage | Numeric per-route tolerances; signature method; protected-property exclusions; import severity policy; aggregation decision table. |
| [PRD-006](../product-source/MODELLOCK-PRD-006_v1.3.docx) | PRD-004 scene model<br>PRD-005 permission policy<br>PRD-007 operation catalogue<br>PRD-009 lineage<br>PRD-012 provider privacy | Operation catalogue/schema; confidence corpus/threshold; AI provider/model and retention; tool policy; reusable approval scope/revocation. |
| [PRD-007](../product-source/MODELLOCK-PRD-007_v1.3.docx) | PRD-004 canonical scene<br>PRD-005 geometry policy<br>PRD-006 operation plans<br>PRD-008 renderer capability<br>PRD-009 versioning | MVP PBR channels; colour management/output map formats; UV repair scope; HDRI/material rights; appearance QA rubric. |
| [PRD-008](../product-source/MODELLOCK-PRD-008_v1.3.docx) | PRD-004 scene<br>PRD-005 verification<br>PRD-007 materials<br>PRD-009 outputs<br>Cloud storage and job infrastructure | Production renderer; GPU provider/hardware; profile presets; output formats; concurrency/memory envelope; P50/P95 and GPU cost ceilings. |
| [PRD-009](../product-source/MODELLOCK-PRD-009_v1.3.docx) | PRD-001 ownership<br>PRD-005 verification<br>PRD-006 conversation lineage<br>PRD-008 render jobs<br>PRD-012 retention | Output format/metadata contract; signed-link expiry; version retention; deletion/audit interaction; report export scope. |
| [PRD-010](../product-source/MODELLOCK-PRD-010_v1.3.docx) | PRD-001 account<br>PRD-008 telemetry<br>PRD-011 admin<br>PRD-012 privacy<br>Payment provider | Written pilot entitlement/allowance policy; paid-release decision; charge treatment for preview/final/fail/cancel; currency/tax/provider only if paid. |
| [PRD-011](../product-source/MODELLOCK-PRD-011_v1.3.docx) | PRDs 001–010<br>Telemetry/observability selection<br>Security/privacy policy | Canonical admin role matrix; time-bound support access; event dictionary/retention; alert thresholds; on-call/runbook ownership. |
| [PRD-012](../product-source/MODELLOCK-PRD-012_v1.3.docx) | All PRDs<br>Identity/storage/AI/GPU/analytics/payment providers<br>Legal/security review | Threat model; data jurisdictions/regions; retention/backups; encryption/key provider; incident response; AI provider no-training terms. |

## Cross-module failure paths

Master A13.4 assigns joint responsibility for the following branches. Exercise each branch before treating its workflow as covered.

| Workflow | Mandatory branches to specify and test | Owner modules |
| --- | --- | --- |
| Upload/import | Interrupted upload, invalid signature, unsupported schema/route, missing asset, parser timeout, partial recovery, retry and duplicate submission. | PRD-002/003/012 |
| Scene/workspace | No camera, multiple scenes, unsupported entities, unknown object IDs, selection mismatch, stale scene version and source re-import. | PRD-004/005 |
| AI operation | Ambiguous target, low confidence, invalid operation, prompt injection, stale approval, revoked permission, provider timeout and execution rollback. | PRD-005/006/007 |
| Rendering | Queue full, insufficient GPU memory, estimate unavailable, cancellation race, worker interruption, retry, verification timeout and output expiry. | PRD-008/009/010 |
| Account/privacy | Concurrent edits, session revocation, access request, consent revocation, deletion hold, backup/subprocessor completion and support access expiry. | PRD-001/011/012 |
| Design system | Token missing, component exception, contrast regression, viewport overflow, keyboard-only path, screen-reader announcement and theme persistence. | PRD-013 + all visible modules |

## Shared design responsibilities

PRD-013 §16 and each module’s Appendix C assign the following responsibilities. PRD-013 A6 lists remaining design handoff blockers.

| Related document | Integration responsibility |
| --- | --- |
| MODELLOCK-MPRD-001 | Defines design governance and makes PRD-013 the authority for brand identity, shared components, themes and visual standards. |
| PRD-001 Identity / Projects | Account screens, onboarding, dashboard, profile, project cards and preferences consume PRD-013. |
| PRD-002 File Ingestion | Upload, import audit and diagnostics use shared file, alert, progress and error components. |
| PRD-003 Compatibility Registry | Customer directory, filters, status labels and internal registry use shared tables and status semantics. |
| PRD-004 Canonical Scene / Workspace | 3D viewport, inspector, object tree, scene/camera controls and responsive panels follow workspace design specifications. |
| PRD-005 Geometry Assurance | Protection indicators and verification reports follow accessible status/label patterns; visual design must not imply unearned guarantee. |
| PRD-006 Conversational AI | Chat, operation-plan, confidence, approval and clarification components follow common conversation patterns. |
| PRD-007 Materials / Lighting | Material cards, swatches, PBR maps and lighting controls use common tokens and preview/approval patterns. |
| PRD-008 Rendering | Render tiers, queue, progress and failure messages use shared rendering feedback components. |
| PRD-009 Versions / Outputs | Gallery, comparison, download and report layouts use common output/history components. |
| PRD-010 Billing / Metering | Plan, usage and limit screens use transparent, non-manipulative commercial components. |
| PRD-011 Admin / Analytics | Internal dashboards, registry management and support surfaces use the same component and accessibility contracts with role-appropriate density. |
| PRD-012 Security / Privacy | Consent, deletion, access and security notices use approved form, alert and confirmation patterns. |

## Service and data boundaries

Filter the [service inventory](api-service-inventory.csv) by PRD, section and kind. Master §12 and A6 supply complementary entity descriptions. A5 gives inputs and outputs at the product level. Module §6 supplies fields, §9 names events, and A4 groups operations using the source’s wording. Slashes preserve grouped actions. PRD-013 §14 describes design artefacts, with a token export contract in §7.4.

For every A4 operation, specify caller and owner, authorization, request and response schemas, validation, errors, idempotency, timeout and retries, asynchronous transitions, correlation, audit and version compatibility. Module D3 also requires field dictionaries, status and error mappings, concurrency semantics and approved service and event contracts before engineering commitment. No transport, API path or deployed service is implied.
