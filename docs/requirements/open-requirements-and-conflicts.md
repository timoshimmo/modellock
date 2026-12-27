# Open requirements and conflicts

Prompt 01 identifies issues for review. No waivers, approvals, test results or audit closures are recorded here. Use the [source register](source-document-register.csv) for document versions and the [decision register](product-decision-register.csv) for original wording. Master v1.3 A13.1 governs precedence. Feature details use 001–012 v1.3 and shared design uses 013 v1.1.

## Decision records

The 146 rows represent source occurrences. Master §2.2 calls MDR-DEC-001–014 agreed, but §18 lacks signed approvals. They remain documented product constraints. Master §16 OD-001–012 and PRD-013 §15 BDS-OD-001–007 are open. BDS-R-008 and BDS-R-009 are risks. Blank IDs indicate unnumbered source text, located by section and one-based item. Blank owner or date means no explicit attribution in that row. Product should obtain dated approval records before changing status.

Master §10.1 candidates, §16 decisions, A10 blockers and module §§11, A5 and D5 overlap. For example, OD-005 recurs in PRD-008 and the renderer handoff gate. Retain these occurrences until the rendering lead and Product link the same benchmark and approval to each applicable gate. No technology is selected by inclusion here.

## Questions requiring review

| Source and affected scope | Gap or overlap | Required review and evidence |
|---|---|---|
| Master A2 and A13.2, MDR-DEC-007, AI-FR-006/013 | Operation plan uses AWAITING_APPROVAL, STALE and APPLIED. Operation approval uses PENDING_APPROVAL, EXPIRED and EXECUTED. The two lifecycles lack an explicit crosswalk. | Architect, AI and Product must distinguish lifecycle states and approve transitions, invalidation and retry semantics for AI-QA-006/013. Never execute a stale approval. |
| Master §5, A3 and A13.3, PRD-001/011/012 D5 | Role summaries repeat authority at differing granularity. A13.3 supplies logical roles only. | Security and module owners must approve grants, ownership checks, support expiry and denial evidence including IAM-T-001/005. |
| MDR-DEC-008/009/013, OD-004/008, Master A10 and GEO-FR-010/011 | Route coverage, import eligibility and per-dimension verification are distinct. Aggregate decision table, numeric route profiles and freshness thresholds remain open. | Interoperability, geometry, Product and QA must approve profiles, evidence and negative fixtures. GEO-QA-010/011 cannot establish universal compatibility. |
| OD-009/010/011, Master A1 and BILL-FR-006/008 | Pilot defaults overlap open commercial and account decisions. Metering is required even for a complimentary pilot. | Founder and Product with Finance must document pilot scope, charging and exceptions. Payment integration needs explicit paid-release approval. Mode B remains separately gated. |
| Feature appendices B, C and D, e.g. PRD-006 AIUX-FR-001 | Appendix B predates C2 design additions. C3 has AIUX-QA-001 but no explicit requirement key. D1 scenarios need fixture and execution links. | QA and Design must verify proposed links, including US-AI-002, screen IDs and component states. A shared number or topic cannot establish coverage or a passing run. |
| Master A13.6, repeated feature Appendix C, PRD-013 A5–A7, BDS-FR-016 | Shared governance recurs across modules. The Must accessibility check coexists with pending target ratification and missing signed visual artefacts. | Founder, Design, Engineering and QA must confirm supported devices, semantic tokens, target, exceptions and BDS-QA-003/009 evidence. |
| Master A10, A13.5 and PRDs 001–012 D3 | Logical interfaces do not specify all field constraints, permission scopes, errors or retries. | Architect and service owners must supply approved schemas, data dictionaries and executable contract tests. |

## Audit provenance

Independent audit v1.1 assesses **pack v1.2**. Its 35 findings comprise AUD-C-01–06, AUD-H-01–19 and AUD-M-01–10. Master v1.3 A13.9 groups corrections but omits an explicit mapping for **AUD-H-01 through AUD-H-07** covering customer evidence, authority, alternate flows, specificity, stories, QA and numerical targets. Review these individually in Prompt 02. Compare the audit’s §7 duplication concerns with current A13.2–A13.4 and PRD-013. Require evidence for every disposition, including grouped editorial claims. Master A13.8 and module D6 still gate engineering handoff.

## Traceability exceptions

Use [coverage](coverage.csv) to prioritize review. Filter the [matrix](requirements-traceability.csv) to FR and NFR with an empty QA test ID, and the [test inventory](test-inventory.csv) to an empty Requirement IDs field.

- **14 Must requirements** in C2 lack explicit requirement-to-test links. C3 supplies 14 related checks. QA and Design should verify each assertion against the full acceptance criterion before recording any links. Matching prefixes or ordinals are insufficient.
- **NFR-001 through NFR-012** have verification guidance but no explicit test IDs. Engineering and QA need measurable thresholds where applicable, negative cases and evidence ownership. These 12 and BDS-FR-001 through 004 have no priority in their source tables.
- **132 unmapped test IDs** consist of 60 A3 module tests, 14 C3 checks and 58 D1 fixtures in PRDs 001–012. The remaining 161 test IDs participate in 178 explicit links. The 147 Appendix B assertions need executable setup, fixtures and results. A single design test can cover several requirements.
- No source table establishes a complete per-requirement story, operation, screen, release or ownership crosswalk. Review candidate stories and module scope before adopting them. All implementation links and run evidence remain outstanding. There is no product code in the baseline to check for untraced implementation.
