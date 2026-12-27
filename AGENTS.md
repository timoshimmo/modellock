# MODELLOCK repository instructions

## Mission and source of truth
Build MODELLOCK by Echiche as a standalone, AI-assisted architectural visualisation product. The Master PRD v1.3 and feature PRDs 001–012 v1.3 govern product-wide and module requirements; PRD-013 v1.1 governs brand, UX/UI and design-system requirements. Source documents are in `docs/product-source/`. Read only the relevant requirements for the task; use the traceability register and architecture docs for navigation.

## Product invariants
- Mode A — Model-Locked Rendering — is flagship/MVP priority; Strict Render is default.
- The validated imported 3D scene is the authority for protected geometry, object placement and locked camera state.
- Original uploaded source files and validated import baselines are immutable.
- Approved visual changes are separate, reversible and versioned.
- AI may inspect, explain, recommend and propose structured operations; deterministic policy validates them; explicit user approval is required by default; deterministic execution applies approved operations.
- AI cannot directly mutate protected scene state, protected geometry or locked cameras, and cannot bypass server-side authorization.
- Geometry verification is deterministic and scene-data based, not prompt-only or pixel-only. Missing/inconclusive evidence is never a verified PASS. Geometry, camera and appearance results remain distinct.
- Phase 1 compatibility covers all nine source applications and IFC/FBX routes wherever actually available: Revit, SketchUp Pro, Archicad, Rhino/VisualARQ, Vectorworks, Allplan, Blender/Bonsai, Civil 3D and 3ds Max. Do not invent or overstate export support.
- Customer-facing and internal compatibility registry surfaces are required. Compatibility claims are bound to exact app/version/export route/importer build and reviewed evidence.
- Primary outputs are photorealistic still images, saved views, revisions and verification reports. Essential workflow spans phone and laptop; final rendering is cloud-authoritative.
- No blanket zero-distortion, universal compatibility or unqualified verification claim. Sketch-to-Render remains secondary/experimental and cannot imply Mode A assurance.
- Customer project data is confidential; AI training use requires explicit consent and approved provider/data terms.

## Decision and change control
- Preserve source PRDs, requirement IDs, decision IDs, test IDs, versions and wording. Never silently change product scope or approved decisions.
- The independent audit targets v1.2. Reconcile each finding against v1.3 and its revision appendices; status requires evidence, not inference.
- Candidate technologies in the PRD are not approved selections. Record consequential choices in ADRs with trade-offs, evidence, owner and approval.
- Unknowns remain explicit. Propose a reversible experiment or options; do not fabricate missing thresholds, compatibility, approval or test results.

## Safe engineering and completion
- Inspect repository/Git state before edits; preserve user work; use a plan for multi-module/high-risk changes.
- Never expose secrets, upload customer files to external services, provision paid infrastructure, make production changes, deploy, delete data or incur charges without explicit human approval.
- Enforce server-side ownership/authorization; isolate untrusted file parsers; use typed/versioned contracts, stable errors, idempotency and explicit state transitions.
- Use `.agents/skills/` for narrow repeatable workflows when relevant; see `PLANS.md` and `prompts/` for stage sequencing. Role charters in `roles/` are reusable delegation briefs, not auto-registered subagents.
- Run relevant tests and report exact commands/results. Do not over-test unrelated modules; expand testing proportionally to risk.
- Keep `docs/requirements/requirements-traceability.csv`, blocker register, ADRs, test evidence and build log current.
- A requirement is done only when its acceptance criteria have passed with evidence and required reviews/approvals are recorded.

## Reporting
For each meaningful task report: scope, requirement IDs, files changed, decisions/open questions, tests and results, independent review, remaining risks/blockers, next safe task and any human approval needed.
