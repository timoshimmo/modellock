# Prompt 01 — Source Ingestion and Complete Requirements Inventory

Act as the Product Requirements Guardian, Technical Product Manager and Technical Writer. Read the Master PRD v1.3, the combined product documentation pack v1.3, all individual PRDs 001–012 v1.3, PRD-013 v1.1 and the supplied audit/revision materials in `docs/product-source/`.

## Rules
- The individual module PRDs are authoritative for their own feature detail; the Master PRD governs product-wide decisions; PRD-013 governs shared branding/design-system requirements.
- The combined pack is a navigation/consolidation aid. Detect omissions or discrepancies against the individual source documents.
- Preserve every original requirement ID, test ID, decision ID, priority, version, status and wording where practical.
- Never infer that an item is implemented merely because it appears in a PRD.
- Mark source claims as `documented`, `approved`, `assumption`, `open decision`, `implemented with evidence`, or `not verified` as appropriate.

## Tasks
1. Create a document register with filename, document ID, version, status, date, document role, and hash.
2. Extract all product decisions into `docs/governance/product-decision-register.csv`.
3. Extract every functional requirement, non-functional requirement, UX/UI requirement, data/API requirement, security requirement, and test ID into a normalized requirements traceability matrix.
4. For each requirement capture: requirement ID; source PRD and section; exact/faithful requirement statement; priority; actor; trigger/preconditions; expected behaviour; acceptance criteria; linked user story; linked screen/component ID; linked API/data entity; linked QA test ID; dependencies; current implementation status; evidence link; owner; release stage; blocker status.
5. Build a product capability map, PRD dependency map, user-role map, user-journey inventory, canonical status-vocabulary inventory and API/service operation inventory.
6. Identify duplicated, conflicting, underspecified or untraceable requirements without resolving them silently.
7. Create a concise executive product specification index so an engineer can find requirements without rereading 224 pages every time.
8. Preserve source files unchanged. Store extracted indexes under `docs/requirements/` and reference original page/section/PRD IDs.

## Required outputs
- `docs/requirements/source-document-register.csv`
- `docs/requirements/requirements-traceability.csv`
- `docs/requirements/product-decision-register.csv`
- `docs/requirements/capability-map.md`
- `docs/requirements/dependency-map.md`
- `docs/requirements/open-requirements-and-conflicts.md`
- `docs/requirements/role-and-screen-inventory.md`

Before finishing, perform a completeness check against all 13 PRDs and report counts of requirements and tests captured per PRD. Do not begin coding.
