# MODELLOCK approval matrix

**No sign-off is recorded here.** This matrix routes decisions under Master v1.3 A13.1, A13.3 and A13.8, PRDs 001–012 v1.3 and PRD-013 v1.1. See the [source register](source-document-register.csv) and [blocker register](blocker-register.csv). Audit v1.1 findings concern v1.2 and provide review references only.

## Required release authorities

For each decision collect **all applicable Master gate approvals plus all row-specific approvals** in the blocker register, including relevant module, specialist, licensing and legal reviews. A shared role may explicitly sign across several linked decisions. Record scope for each. A row owner assembles evidence and cannot waive another authority. Where domain assignments below go beyond named PRD roles, they are proposed review routing pending confirmation.

| Master A13.8 gate | Required approving roles | Minimum evidence before sign-off |
|---|---|---|
| Geometry assurance | Geometry Engineering + QA + Product | Approved route tolerances, labelled mutations and proof that missing evidence cannot pass |
| Import eligibility | Interoperability Lead + QA | Approved severity and eligibility rules, route evidence and explicit unsupported routes |
| Canonical scene/API | Technical Lead + Product | Approved schema, units, axes, payload contracts, states and errors |
| Security/privacy | Security/Privacy + Technical Lead + Founder | Threat model, regions, keys, retention and deletion controls, binding provider no-training terms |
| Renderer/performance | Rendering Lead + Product + Finance | Benchmarks, profiles, GPU limits, P50/P95 targets and cost ceiling |
| Design/brand | Founder + Design Director + Product + QA | Approved brand, themes, tokens, component and screen specifications, device matrix and accessibility criteria |
| Pilot release | Founder + Product + Engineering + QA + Security as applicable | All applicable gates passed, no unresolved Critical defect, every required Must test passed with evidence, named approver and expiry for each permitted exception |

Security applies whenever customer data is processed. Master §15 G0–G4 evidence accumulates from import feasibility through geometry, rendering and AI proof to pilot readiness. A successful isolated experiment authorizes no customer processing or production rollout.

## Domain review routing

Use these references to locate related decisions. Apply every relevant gate above across module boundaries. Require qualified human review for each domain and document why any conditional external review does or does not apply.

| Domain and references | Accountable evidence contributors and independent verification | Vendor, licence and qualified legal/privacy checks |
|---|---|---|
| Geometry, PRD-005, AUD-C-01, ML-A10-01 | Geometry Engineering and QA supply comparison rules, mutation fixtures and error rates. Independent geometry reviewer checks route tolerances and camera separation. | Confirm rights for third-party fixtures or libraries. Obtain privacy approval for customer-derived evidence. |
| Import and registry, PRDs 002–003, AUD-C-02, ML-A10-02 | Interoperability Lead and QA validate all nine app families and available routes by version and build. Publisher checks profile, evidence and freshness independently. | Verify SDK, plug-in, bridge and redistribution terms before use. Review public claims and evidence rights before publication. |
| Scene, contracts and recovery, PRD-004 and all D3 sections, AUD-C-03, AUD-C-04, ML-A10-03, ML-A10-04 | Technical Architect supplies typed dictionaries, identity and migration rules, states, errors and retries. Module owners and QA exercise compatibility and recovery. | Check external format and library rights where used. Privacy review for personal fields and transfers. |
| AI operations, PRD-006, AUD-H-14 | AI lead and QA demonstrate calibration, ambiguous cases, injection resistance, policy denial, stale approvals and rollback under G3. Include scene/API and security gates. | Confirm provider rights, regions, retention and binding no-training terms before sending data. Privacy review covers explicit consent and revocation. |
| Materials, rendering and outputs, PRDs 007–009, AUD-C-06, ML-A10-05 | Rendering Lead and Product supply visual rubric, benchmark profiles, lineage and delivery tests. Graphics reviewer, Finance and QA assess fidelity, cost and output safety. | Check asset, HDRI, codec, renderer and GPU terms as applicable. Review hosted data, link access and deletion with Privacy. |
| Identity, support and data lifecycle, PRDs 001, 009, 011–012, AUD-C-05, ML-A10-06 | Security owner and Technical Lead provide isolation, access, expiry, deletion and incident evidence. Independent security review covers parser boundaries and audit logs. | Verify subprocessors and backup commitments. Qualified legal/privacy review required for jurisdictions, transfers, consent, retention, breach response and customer processing. |
| Operations, analytics and reliability, PRD-011, ML-A10-07 | Engineering, Product and QA benchmark reliability, scale and devices. Operations and analytics leads exercise alerts, escalation and privacy controls. | Check monitoring and analytics vendors when used. Privacy review covers event allowlists, consent and expiry. |
| Pilot economics, PRD-010, OD-010, ML-A10-08 | Founder, Product and Finance record pilot mode and limits. QA tests duplicate callbacks, reversals, cancellation and confirmation. | Paid release requires written approval, provider review and qualified tax, payment and privacy review. Complimentary metering needs no payment provider. |
| UX and brand, PRD-013, ML-A10-09, ML-A10-10 | Product Design Lead coordinates Founder, Design Director, Product, Engineering and QA. Accessibility specialist verifies alternatives, contrast and exceptions. | Confirm logo, font, asset and component rights. Refer ownership, public claims and applicable accessibility obligations to qualified counsel. |

## Design and document sign-off

Follow PRD-013 A5 in order. Founder and Product Owner confirm the brief. The Design Director recommends two or three distinct concepts and evaluates them with research/product. The Founder selects the direction and records alternatives and conditions. Design Director and QA approve the production system. Technical Lead, Product and QA approve versioned handoff assets and tests.

Under PRD-013 A4, Product, Design and Engineering approve the device, OS and browser matrix. Record ratification of WCAG 2.2 AA or a formally approved alternative. Obtain Founder sign-off on concept and accessibility review before final colour and font approval. Attach A1 screen specifications, A6 closure evidence and BDS-QA-011 through BDS-QA-014 results. Master A13.6 and PRD-013 A7 leave production UI gated.

For formal document approval use the original sign-off tables. Master §18 lists Founder, Product Owner, Technical Lead, Product Design Lead, QA Lead, Security/Privacy reviewer and Chief Brand Identity / UX/UI Design Director. Module A7 tables for 001–012 list the first six roles. PRD-013 lists Founder, Product Owner, Design Director, Technical Lead, QA Lead and Accessibility/Security reviewer. Blank approval fields confer no authority.

## Independence and exceptions

- Master A13.3 separates tester and publisher. Preserve immutable evidence. Support requires time-limited, reason-coded and audited content approval. Billing authority grants no model access. Administrators cannot override verification. Security may block release.
- Obtain independent QA and domain review of author-supplied evidence. Record named human, role, decision, date, affected requirement and blocker IDs, scope, versions, build, evidence links, limitations and retest triggers. An agent recommendation cannot substitute for a human signature.
- For a permitted handoff exception under module D6, record residual risk, compensating controls, named accountable owner, all applicable authorised signatures, exact scope, expiry, reassessment and rollback conditions. Escalate unclear authority before proceeding. Reopen expired or invalidated decisions.
- Master A13.8 pilot no-go conditions remain binding even with a module exception. Keep unresolved Critical defects and absent Must passes visible. Never turn an exception into a test pass, a compatibility claim or consent.
