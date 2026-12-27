# Prompt 02 · Independent audit reconciliation

**27 December 2026 · Review baseline ff7ee06.** Proceed with controlled discovery only. All six Critical findings still block the affected handoffs. A missing result is not a failed product test. The baseline contains specification and test definitions, with no executed product evidence attached.

## Scope and verdict

The [audit v1.1](../product-source/MODELLOCK_Independent_PRD_Quality_and_Engineering_Readiness_Audit_v1.1.docx) assessed v1.2. We compared its individual corrections with [Master v1.3](../product-source/MODELLOCK_Master_Product_Requirements_Document_v1.3.docx), PRDs 001–012 v1.3 and [PRD-013 v1.1](../product-source/MODELLOCK-PRD-013_v1.1.docx). Master A13.1 controls precedence. Use the [source register](source-document-register.csv) for editions and hashes and the [requirements index](../requirements/README.md) for ID lookups.

| Original severity | Open | Partially resolved | Resolved with evidence | Total |
|---|---:|---:|---:|---:|
| Critical | 0 | 6 | 0 | 6 |
| High | 4 | 15 | 0 | 19 |
| Medium | 2 | 7 | 1 | 10 |
| Total | 6 | 28 | 1 | 35 |

**OPEN** means the decisive artefact or decision is absent, even if the requirement calls for it. **PARTIALLY RESOLVED** means a specific rule, map or other part of the requested correction exists and a material gap remains. Both statuses block the affected scope. **RESOLVED WITH EVIDENCE** applies only to the consolidation of the Master design authority statement. No finding was superseded or deemed inapplicable. No severity was reduced.

Master A13.9 groups findings and omits H-01 through H-07. The rows below evaluate those seven directly. The grouped Medium correction claim does not establish closure. In particular, the design process exists but the founder selection record does not. PRD-013 A2 covers 20 design requirements, while component-specific proof remains incomplete. Across all sources, [26 FR/NFR IDs and 132 test IDs](../requirements/open-requirements-and-conflicts.md) have no explicit counterpart. The current test inventory cannot establish a Must pass.

## Reading the blocker register

The [register](blocker-register.csv) contains 183 distinct **source occurrences**, including overlapping requirements. Use the audit ID to find the original correction verbatim under Required evidence. For each audit row, Current references and Notes give the current basis. The closure packet must also meet the [release gates](release-gates.md) and [approval matrix](approval-matrix.md).

| Identifier | Coverage | Count |
|---|---|---:|
| AUD-C/H/M | Original audit findings, retaining severity | 35 |
| ML-A10 | Existing Master A10 decisions, preserving IDs and responsible roles | 10 |
| ML-001 through ML-012 | One row per semicolon-delimited A5 or D5 item, numbered within its section | 123 |
| ML-013-A5 | Six ordered concept and approval steps | 6 |
| ML-013-A6 | Nine remaining design blockers, excluding the closing explanatory sentence | 9 |

The PRDs assign no audit severity to the additional gates. Their labels identify the source class. Related audit IDs give module-level review context, not equivalence or automatic closure. For example, PRD-005 A5 item 5 covers partial evidence independently of D5 item 5 on aggregation. Keep both. A single signed decision may cover multiple rows only when it explicitly names their scope and evidence.

Owners and stage assignments beyond explicit PRD roles are proposed routing. The approver column includes step-specific recommendations where the design process delegates a recommendation only. Master gate authorities remain cumulative. Target dates and waiver expiries are blank because there is no approved schedule or waiver. Record a named decision maker, date, scope, evidence, build/profile where applicable and independent review before changing disposition. Reassess dependent rows on changes to sources, contracts, builds, rights or providers.

## Critical findings

| Audit ID and original finding | Disposition | Current PRD evidence and remaining gap |
|---|---|---|
| **AUD-C-01** Geometry tolerance profile and comparison algorithm are not approved | PARTIALLY RESOLVED | GEO-FR-005, GEO-FR-010, GEO-FR-012, Master A13.8. Mutation fixtures and missing-evidence rules exist on paper. No calibrated profile, comparison algorithm or error measurements accompany them. |
| **AUD-C-02** Import criticality and render-eligibility decision matrix is incomplete | PARTIALLY RESOLVED | ING-FR-006, ING-FR-009, GEO-FR-003, Master A13.2. Four eligibility outcomes exclude verified rendering on unknown critical facts. No complete per-defect downgrade and aggregation table exists. |
| **AUD-C-03** Canonical Scene Model schema and coordinate contract remain open | PARTIALLY RESOLVED | SCN-FR-009, SCN-FR-010, SCN-FR-012, Master A13.5. Coordinate, identity and unknown-entity obligations are explicit. Typed schema, migration and round-trip evidence are absent. |
| **AUD-C-04** Logical API contracts are not yet implementation contracts | PARTIALLY RESOLVED | Master A5, A13.5, PRDs 001–012 A4/D3, AI-FR-013. Nine logical contracts and module operations identify scope. No validated payloads, event schemas or cross-version error and retry tests exist. |
| **AUD-C-05** Security, privacy and data-processing approvals are incomplete | PARTIALLY RESOLVED | Master A7, A13.8, SEC-FR-008, SEC-FR-010, SEC-FR-012, SEC-FR-013, SEC-FR-014. Isolation, keys, revocation and deletion proof are specified. Missing signed threat model, jurisdiction and lawful-basis decisions, region, processing agreements, incident SLA and tested controls. |
| **AUD-C-06** Production renderer, quality profiles and GPU operating envelope are unproven | PARTIALLY RESOLVED | RND-FR-010, RND-FR-011, RND-FR-014, Master A13.8. Benchmark, profile and admission requirements lack comparable engine runs, memory limits, measured latency or approved economics. |

## High findings

| Audit ID and original finding | Disposition | Current PRD evidence and remaining gap |
|---|---|---|
| **AUD-H-01** Customer segment and problem evidence remain hypotheses | OPEN | Master §3, §19, ADM-FR-007. The evidence disclaimer preserves hypotheses. No interview cohort, switching, correction-time or willingness-to-pay dataset substantiates them. |
| **AUD-H-02** Role, ownership and decision-right matrices are not fully harmonised | PARTIALLY RESOLVED | Master §5, A3, A13.3, IAM-FR-003, ADM-FR-001. Eleven logical roles clarify authority. Resource grants, exceptions and separation-of-duty denial cases remain unsigned. |
| **AUD-H-03** End-to-end flows omit some important alternate and recovery branches | PARTIALLY RESOLVED | Master A13.4, IAM-FR-009, ING-FR-007, AI-FR-013, VER-FR-010. Six workflow families identify failure branches. No complete sequence covers interrupted upload, quota, stale approval and concurrent revisions with state ownership. |
| **AUD-H-04** Requirement specificity is uneven | PARTIALLY RESOLVED | Master A9, PRD-004 §5, SCN-FR-012, PRD-013 §9. The matrix preserves acceptance text for 181 FRs. Platform conditions, four unprioritised design rows and per-row ownership remain unresolved. |
| **AUD-H-05** User-story coverage is thin relative to feature breadth | PARTIALLY RESOLVED | Master §3.1, PRDs 001–012 §4.1, PRD-013 §12. 42 stories and editorial candidates give navigation only. Recovery, permissions, operator needs and system enablers lack a validated story crosswalk. |
| **AUD-H-06** QA mapping notes are generic rather than executable test instructions | PARTIALLY RESOLVED | Master A9, PRDs 001–012 B, C3, D1–D2. 58 D1 cases add specific scenarios. 147 B assertions still need fixture instructions and 132 tests lack explicit requirement links. |
| **AUD-H-07** Non-functional requirements have no approved numerical thresholds | OPEN | NFR-005, NFR-006, NFR-007, Master A8, A10. The evidence list specifies percentiles, not approved numeric objectives. No tier limits, recovery targets or error budgets are signed. |
| **AUD-H-08** Brand and design system is not yet ready for visual implementation | PARTIALLY RESOLVED | Master A13.6, BDS-FR-005, BDS-FR-007, BDS-FR-011, PRD-013 A5–A7. Six process steps define approvals. Final assets, tokens, responsive layouts and signed handoff are missing. |
| **AUD-H-09** Brand/design functional requirements lack explicit requirement-to-test traceability | PARTIALLY RESOLVED | PRD-013 A1–A3, BDS-FR-001 through BDS-FR-020. All 20 FRs map to 14 QA IDs through 31 links. Component and screen bindings, theme fixtures and passing approval records remain absent. |
| **AUD-H-10** Supported browser/device matrix and responsive breakpoints are undefined | OPEN | BDS-FR-004, BDS-FR-017, BDS-OD-004, PRD-013 A4, SCN-FR-007. A4 defers supported devices and breakpoints to approval. No signed browser list or tested viewport widths accompany it. |
| **AUD-H-11** Accessibility target is proposed rather than an approved release requirement | OPEN | BDS-FR-016, PRD-013 §10, A4, BDS-OD-006. WCAG 2.2 AA still needs ratification. Assistive technology scope, 3D alternatives and exceptions are unsigned. |
| **AUD-H-12** Status vocabularies need a single normative dictionary | PARTIALLY RESOLVED | Master A2, A13.2, AI-FR-006, RND-FR-012. Five state families now have names and rules. AWAITING_APPROVAL versus PENDING_APPROVAL and STALE versus EXPIRED still need explicit mapping and negative tests. |
| **AUD-H-13** Data dictionaries remain descriptive, not schema-complete | PARTIALLY RESOLVED | Master §12, A6, A13.5, PRDs 001–012 D3. Entity controls specify dictionary obligations. Typed ERD, precision, retention classes and compatible migration examples remain undelivered. |
| **AUD-H-14** AI evaluation and confidence calibration are not specified enough for release | PARTIALLY RESOLVED | AI-FR-007, AI-FR-010, AI-FR-011, AI-FR-012, PRD-006 D5. Catalogue, grounding and untrusted-content boundaries are documented. No calibrated thresholds or provider-specific refusal regression runs exist. |
| **AUD-H-15** Compatibility profile pass criteria and freshness rules are incomplete | PARTIALLY RESOLVED | REG-FR-005, REG-FR-009, REG-FR-011, Master A13.2. Stale and withdrawn states and evidence privacy are explicit. No signed profile thresholds, expiry window or build invalidation policy exist. |
| **AUD-H-16** Output formats, delivery and retention behaviour are incomplete | PARTIALLY RESOLVED | VER-FR-007, VER-FR-011, VER-FR-012, PRD-009 D5. Authorised delivery and deletion reconciliation are required. Format catalogue, link lifetime and retention schedule remain open. |
| **AUD-H-17** Analytics instrumentation lacks a controlled event contract | PARTIALLY RESOLVED | ADM-FR-005, ADM-FR-008, PRD-011 A4, D5. 93 module event rows identify intent. Typed event contract, deduplication and metric owners still need approval. |
| **AUD-H-18** Privileged support and administrative access lifecycle is incomplete | PARTIALLY RESOLVED | IAM-FR-006, ADM-FR-010, SEC-FR-005, Master A13.3. ADM-FR-010 qualifies approval by policy. Master ROLE-SUPPORT requires time-bound, reason-coded approval and audit for content access. Reconcile before granting access. No ratified grant, step-up, revocation, notification or emergency procedure is demonstrated. |
| **AUD-H-19** Release gates lack measurable pass/fail thresholds and complete ownership | PARTIALLY RESOLVED | Master §15, A13.8, NFR-006. Named authorities and no-go rules now exist. Tier limits, actual run evidence and signed rollback criteria remain outstanding. |

## Medium findings

| Audit ID and original finding | Disposition | Current PRD evidence and remaining gap |
|---|---|---|
| **AUD-M-01** Brand/design governance is duplicated in multiple places | RESOLVED WITH EVIDENCE | Master §9.3, A12.3, PRD-013 §7. Master §9.3 delegates shared design to PRD-013. The next heading is §9.5. No competing §9.4 remains in the current Master. |
| **AUD-M-02** Some v1.2 modules retain v1.1 precedence language | PARTIALLY RESOLVED | Master A13.1, PRDs 001–012 A6 and Appendix B. Current document hierarchy is explicit. A6 still scopes traceability to original and v1.1 requirements. Clarify applicability to later additions. |
| **AUD-M-03** The same design-system integration text is repeated across modules | PARTIALLY RESOLVED | Master §9.3, PRDs 001–012 Appendix C and D4. Shared authority is clear, but repeated integration and handoff language remains across modules. Separate shared policy from local obligations. |
| **AUD-M-04** Role matrices are duplicated without a declared canonical owner | PARTIALLY RESOLVED | Master §5, A3, A13.3. A13.3 supplies canonical logical roles. Earlier summaries lack a controlled derivative mapping and actual scopes await module approval. |
| **AUD-M-05** Screen inventory does not use stable screen/component IDs consistently | PARTIALLY RESOLVED | PRD-013 A1, BDS-FR-010, BDS-FR-011, PRDs 001–012 D4. 19 screen IDs exist. The 13 component families lack a complete stable component-to-state, token and test crosswalk. |
| **AUD-M-06** Product and design success criteria lack approved baselines and target values | OPEN | Master §13, PRD-013 §17, ADM-FR-006. Measures are named. No measured baseline, target or accepted decision boundary accompanies the metrics. |
| **AUD-M-07** Distinct customer outcomes for platform and design capabilities are not always explicit | PARTIALLY RESOLVED | Master §7, A1, ADM-FR-006, PRD-013 §16. Capability groups, MVP labels and design responsibilities exist. Operator outcome and release scope are not linked for every enabling service. |
| **AUD-M-08** Source and decision history is not fully versioned | PARTIALLY RESOLVED | Master §2.2, §16, PRD-013 §15, governance/product-decision-register.csv. 146 occurrences include 35 source IDs. Unsigned decisions and missing dates, rationale and evidence prevent a complete history. |
| **AUD-M-09** Brand creative direction is proposed but not linked to a formal concept-selection process | PARTIALLY RESOLVED | PRD-013 A5 steps 1–6, BDS-OD-001. A5 specifies two or three concepts and selection criteria. No founder decision with alternatives and rationale is attached. |
| **AUD-M-10** Photorealistic quality and professional acceptance rubric is not operationalised | OPEN | MAT-FR-011, RND-FR-010, PRD-007 A5 and D5, Master A8 Quality and §15 G2. The old §20 reference has no current Master counterpart. A8 requires a rubric. No calibrated scenes, scoring guide or reviewer agreement threshold exists. |

## Recommended sequence

1. Start with synthetic units, missing assets, coordinate transformations and labelled mutations. Draft the schema, state and error crosswalk, eligibility rules and access matrix in parallel. Preserve failed and inconclusive cases.
2. Use inert AI proposals and a mock queue to test denial, expiry, retry and rollback. Compare provisional themes and interaction alternatives. Prepare a common rendering corpus and scoring procedure before any separately authorised benchmark.
3. Hold production contracts, production UI, paid GPU commitments, customer data, public compatibility or verification claims and pilot launch. The responsible humans must review actual evidence and sign the applicable gates. Neither this register nor a later architecture decision alone authorises release.
