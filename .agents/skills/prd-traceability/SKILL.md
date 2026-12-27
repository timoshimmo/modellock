---
name: prd-traceability
description: Extract and maintain traceability between MODELLOCK source PRDs, implementation, UI/API artefacts and tests. Use when adding, changing or auditing requirements.
---

# PRD traceability workflow

1. Locate the specific Master/feature PRD sections relevant to the task. Do not reread the entire pack unless the task changes global scope.
2. Preserve source requirement, decision, screen, test and version IDs.
3. Update the register with source, faithful requirement, priority, release stage, owner, implementation link, evidence and disposition.
4. Flag ambiguity, contradiction and missing acceptance criteria. Never silently resolve a product decision.
5. Require every Must requirement to map to applicable implementation and an executable test/evidence record before its release gate.
6. Report orphan requirements, tests and implementation without traceability.

Use `templates/requirements-traceability-template.csv` as the starting schema. Keep original source documents unchanged.
