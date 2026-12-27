# MODELLOCK product specification index

**Prompt 01 · 27 December 2026 · Draft requirements.** Start with the [capability map](capability-map.md#module-index) for direct links to every module. Master v1.3 governs product decisions. PRDs 001–012 v1.3 govern feature details. PRD-013 v1.1 governs shared design. The [source register](source-document-register.csv) identifies each edition, its status and SHA-256 digest.

## What the product must preserve

Mode A starts with a supported IFC or FBX route, a validated scene and an immutable baseline. Strict Render is the default. The AI can propose a change. Policy validation and approval precede deterministic execution. Keep changes reversible, record lineage and report geometry, camera and appearance independently. Missing evidence cannot establish a pass. Mode B is experimental. See Master §§2.2, 5.1, 6 and A13.

| Engineering question | Where to look |
|---|---|
| What is in scope and who decides? | [Decisions and open choices](product-decision-register.csv), Master §§2.2, 6.3, 16 and A1 |
| Which modules must agree? | [Dependencies](dependency-map.md), [logical operations, events and data](api-service-inventory.csv) |
| Who may act, and on which surface? | [Roles, screens and components](role-and-screen-inventory.md), [stories](story-inventory.csv) |
| What happens on failure, cancellation or retry? | [Journeys, recovery and status vocabulary](journey-and-status-inventory.md) |
| What should a test demonstrate? | [Traceability](requirements-traceability.csv) → [explicit links](requirement-test-links.csv) → [test definitions](test-inventory.csv) |
| What still needs review? | [Conflicts and gaps](open-requirements-and-conflicts.md), [handoff blockers](../governance/blocker-register.csv) |

## Coverage by source

The [coverage data](coverage.csv) counts source-defined FR/NFR IDs separately from supporting rows. Tests are distinct source IDs, including test-plan assertions. Linked means a source mapping exists. No product tests have run.

| Source | FR/NFR | Supporting rows | Tests | Requirements linked | Tests without a link |
|---|---:|---:|---:|---:|---:|
| Master | 12 | 252 | 0 | 0 | 0 |
| 001 Identity and projects | 13 | 52 | 22 | 11 | 11 |
| 002 Ingestion | 12 | 55 | 22 | 11 | 11 |
| 003 Compatibility | 12 | 62 | 21 | 11 | 10 |
| 004 Scene and cameras | 14 | 56 | 24 | 12 | 12 |
| 005 Geometry | 14 | 58 | 24 | 13 | 11 |
| 006 Conversation and operations | 14 | 59 | 24 | 13 | 11 |
| 007 Appearance and lighting | 15 | 56 | 25 | 14 | 11 |
| 008 Rendering | 15 | 60 | 25 | 14 | 11 |
| 009 Versions and delivery | 13 | 55 | 23 | 12 | 11 |
| 010 Entitlements and usage | 12 | 55 | 22 | 11 | 11 |
| 011 Administration | 12 | 55 | 22 | 11 | 11 |
| 012 Security and privacy | 15 | 58 | 25 | 14 | 11 |
| 013 Brand and design | 20 | 180 | 14 | 20 | 0 |
| **Total** | 193 | 1113 | 293 | 167 | 132 |

## Reading the matrix

- Filter **Record type** to FR or NFR for the 181 module requirements with acceptance criteria and 12 Master non-functional requirements with verification guidance. The remaining 1,113 rows preserve unnumbered obligations and context, including data fields, error paths, workflows, gates and design controls. A row can contain several related rules. Avoid counting these as additional approved features.
- **Locator** counts nonempty body paragraphs and tables in document order, starting at B001. R01 is the first row after the table header. LOCAL identifiers use the module number or M and that locator. They are editorial keys for these exact files. For example, filter PRD-006 by AI-FR-006, follow AI-QA-006 to its expected assertion, then review the operation states in Master A2 and A13.2.
- **Candidate story ID** is an editorial suggestion for review, never a source assertion. Use [module context](module-context.csv) keyed by PRD for actors, dependencies, data and surfaces. Screen references indicate ownership in PRD-013 A1. They do not grant permissions or prove per-requirement UI coverage. API scope identifies logical operations. Precise bindings to screens, fields and endpoints need specification.
- **Document owner** comes from document control. Blank owner, stage, approver, evidence or blocker IDs indicate no verified assignment at that level. Review Master A1, A10 and A13.8 and the module handoff sections before assigning release scope. A blank does not clear a gate. Trigger text is extracted from explicit Given clauses. Read the full acceptance criterion for conditions and exceptions.
- Both registers shared with [governance](../governance/) are byte-identical snapshots. Update both copies together. Keep the 146 decision, risk and handoff entries separate by source occurrence. Only 35 have explicit IDs.

## Completeness and limits

The [verification record](../../harness/code_review/prompt-01.md) covers source integrity and traceability. The combined document reproduces the standalone texts and tables in order. The independent audit targets v1.2. Its findings still require comparison to v1.3 and closure evidence in Prompt 02.
