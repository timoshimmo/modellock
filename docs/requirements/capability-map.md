# MODELLOCK capability map

For Mode A, start with an owned project and an exact export route. Validate the import before taking an immutable baseline. An approved change creates a reversible scene version. The final image needs traceable verification of geometry, camera and appearance. A successful render alone provides no assurance of fidelity.

## Product scope

[MPRD-001](../product-source/MODELLOCK_Master_Product_Requirements_Document_v1.3.docx) v1.3 §7 supplies the domain, capability groups and MVP wording. The final column is a navigation aid to module numbers. PRD-012 governs access, data protection and retention throughout. PRD-013 covers shared visual behaviour on every visible surface.

| Domain | Capability groups | MVP | Related PRDs |
| --- | --- | --- | --- |
| Identity/projects | Accounts, ownership, persistence, basic administration | Must | 001 |
| File ingestion | IFC/FBX upload, validation, packaging, provenance, retry | Must | 002 |
| Compatibility registry | Nine-app Phase 1 scope, public registry, internal test system | Must | 003 |
| Canonical scene | Object identity, hierarchy, units, transforms, scenes/cameras | Must | 004 |
| Workspace | Viewport, selection, inspector, scene/camera controls | Must | 004 |
| Source-state audit | Materials, UVs, textures, lights, environment and warnings | Must | 007, 004 |
| Geometry assurance | Immutable baseline, manifest, import and render gates | Must | 005 |
| Conversational AI | Contextual chat, scene explanation, operation planning | Must | 006 |
| Approval/versioning | Approval, rejection, reversible overlays, rollback | Must | 006, 009 |
| Materials/lighting | Controlled variants, scoped PBR and lighting workflows | Must, controlled | 007 |
| Rendering | Preview/final stills, queue, progress, cloud GPU, telemetry | Must | 008 |
| Output | Saved views, history, downloads, verification report | Must | 009 |
| Commercial controls | Pilot entitlements, usage ledger, limits and cost safeguards; payment-provider integration gated | Basic Must; payment integration conditional | 010 |
| Admin/analytics | Registry publishing, job monitoring, telemetry, feedback | Internal must | 011, 003 |
| Brand identity and design system | Brand strategy, logo, themes, tokens, reusable components, screen specifications, responsive design, accessibility and design QA (PRD-013) | Must | 013 |

## Release boundaries

Master A1 qualifies §7. These are planned boundaries. Compatibility claims require evidence for the exact application version, export path and importer build.

| Capability | Stage 0 / Stage 1 | Stage 2 pilot MVP | Paid/commercial expansion |
| --- | --- | --- | --- |
| Accounts and projects | Prototype identity may be controlled/test-only. | Standalone individual accounts, private projects, ownership and cross-device continuity. | Studio organisation roles only after validated demand. |
| Usage and cost | Capture GPU/job cost telemetry. | Entitlements, quotas, usage ledger, cost safeguards and complimentary pilot rules. No payment provider required by default. | Payment provider, subscriptions, invoicing and tax only after explicit paid-pilot decision. |
| Compatibility | Test corpus includes all nine Phase 1 apps and available IFC/FBX routes. | Publish only route/version combinations passing approved validation profile. | Expand format/application coverage from demand and test evidence. |
| Mode B | No dependency for Mode A feasibility. | Optional, narrowly scoped experiment only if capacity and customer evidence allow. | Expand only after separate product gate. |

## Module index

Each link opens the individual PRD. The outcome comes from §1 and the ID range from the functional tables. See [traceability](requirements-traceability.csv) for individual priorities, acceptance criteria and test links.

| Source | Outcome | FR lookup |
| --- | --- | --- |
| [PRD-001](../product-source/MODELLOCK-PRD-001_v1.3.docx) User Identity, Accounts and Project Management | Provide secure individual accounts and persistent project containers for source files, scenes, conversations, approved operations, saved views, renders and verification records across devices. | IAM-FR-001–011, IDUX-FR-001–002 |
| [PRD-002](../product-source/MODELLOCK-PRD-002_v1.3.docx) 3D File Ingestion, Validation and Interoperability | Accept supported IFC and FBX files, preserve source provenance and linked assets, execute validated import paths and present diagnostics before a scene is represented as safe to render. | ING-FR-001–011, FILEUX-FR-001 |
| [PRD-003](../product-source/MODELLOCK-PRD-003_v1.3.docx) IFC/FBX Compatibility Registry and Validation Management | Provide a customer-facing compatibility directory and internal evidence system for each source application/version/export-route/format combination. | REG-FR-001–011, REGUX-FR-001 |
| [PRD-004](../product-source/MODELLOCK-PRD-004_v1.3.docx) Canonical Scene Model, 3D Workspace and Scene Management | Provide a renderer-independent scene representation and an interactive workspace to inspect objects, hierarchy, scenes, cameras, source state and rendering context. | SCN-FR-001–012, SCNUX-FR-001–002 |
| [PRD-005](../product-source/MODELLOCK-PRD-005_v1.3.docx) Geometry Assurance, Import Fidelity and Strict Render | Enforce technical protection of validated geometry and locked camera state, separate import fidelity from post-operation integrity and report exactly what was verified. | GEO-FR-001–013, GEOUX-FR-001 |
| [PRD-006](../product-source/MODELLOCK-PRD-006_v1.3.docx) Conversational AI, Scene Understanding and Structured Operation Planning | Translate user visual intent into grounded, inspectable and permission-checked scene operation plans. AI proposes; deterministic services validate and commit approved operations. | AI-FR-001–013, AIUX-FR-001 |
| [PRD-007](../product-source/MODELLOCK-PRD-007_v1.3.docx) Material, Texture and Lighting Management | Inspect and preserve source appearance state, then support approved reversible visual enhancement using controlled material, texture, lighting and environment operations. | MAT-FR-001–014, MATUX-FR-001 |
| [PRD-008](../product-source/MODELLOCK-PRD-008_v1.3.docx) Rendering Engine, Cloud GPU Workers and Job Orchestration | Render deterministic still images from approved canonical scene versions, provide preview-to-final tiers, optimise repeated camera renders and manage GPU resources with observable cost and failure states. | RND-FR-001–014, RND-UX-FR-001 |
| [PRD-009](../product-source/MODELLOCK-PRD-009_v1.3.docx) Scene Versions, Render History, Verification Reports and Output Delivery | Maintain trustworthy lineage from source model through approved operations and render jobs to immutable image artifacts and reports, while allowing comparison and safe restoration. | VER-FR-001–012, OUTUX-FR-001 |
| [PRD-010](../product-source/MODELLOCK-PRD-010_v1.3.docx) Subscriptions, Usage Metering and Rendering Cost Controls | Provide transparent commercial entitlements and usage measurement while protecting the service from unbounded GPU spend and showing customers the cost/credit implications of rendering. | BILL-FR-001–011, BILLUX-FR-001 |
| [PRD-011](../product-source/MODELLOCK-PRD-011_v1.3.docx) Administration, Product Analytics and Operational Monitoring | Enable authorised teams to operate the pilot, monitor compatibility/render health, diagnose issues and measure product outcomes without unnecessary exposure of customer data. | ADM-FR-001–011, ADMUX-FR-001 |
| [PRD-012](../product-source/MODELLOCK-PRD-012_v1.3.docx) Security, Privacy, Data Retention and Governance | Protect source models, project data, conversations, renders and business information through least-privilege access, secure file handling, encryption, auditability, retention/deletion and explicit consent for training use. | SEC-FR-001–014, SECUX-FR-001 |
| [PRD-013](../product-source/MODELLOCK-PRD-013_v1.1.docx) Brand Identity, UI/UX and Digital Product Design System | Establish a distinctive and coherent MODELLOCK brand identity and a production-ready digital product design system across the web application, responsive phone experience, public compatibility directory, marketing surfaces, product communications and documentation. The system must communicate professional trust, design precision and approachable intelligence while making complex 3D workflows understandable. | BDS-FR-001–020 |

See the [dependency map](dependency-map.md) for cross-module responsibilities, handoff conditions and contract boundaries.
