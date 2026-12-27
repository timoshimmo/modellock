# MODELLOCK release gates

**Recommendation at ff7ee06 — REJECT engineering handoff and pilot release.** Bounded discovery can proceed. The review covers Master PRD v1.3 §§6.3, 15, A10 and A13.8, modules 001–012 v1.3 and design PRD-013 v1.1. The independent audit v1.1 assessed the v1.2 pack. This recommendation rests on missing approvals and delivery evidence in the current checkout. It does not carry forward the old verdict automatically.

The [requirement index](../requirements/requirements-traceability.csv) and [test inventory](../requirements/test-inventory.csv) describe intended outcomes. None of the 293 indexed tests has verified execution evidence at this baseline. **BLOCKED** is the current decision for each gate. **NOT_RUN** applies to product tests in this review. No build, pilot, benchmark or user-data processing occurred. References below identify required evidence, not completed runs. Check the [blocker register](blocker-register.csv) for all related module A5/D5 items, including repeated source occurrences.

## Stage decisions

A stage describes scope. A proof addresses one capability and can contribute to several stages. For example, Stage 0 needs geometry and rendering evidence even though G1 and G2 have higher numbers. The crosswalk and coordinating owners below are proposed review assignments. Master §6.3 supplies the exit criteria and A13.8 supplies mandatory approvals for affected gates.

| Stage | Minimum exit packet | Proof dependencies | Coordinator | Result |
|---|---|---|---|---|
| 0 · Feasibility | Repeatable route and adapter results for nine applications, known limitations, material-complete and geometry-only fixtures, camera inventory, immutable baseline, safe override, verification and renderer benchmark | G0–G2 on controlled corpus | Interoperability lead | BLOCKED |
| 1 · Flagship prototype | Controlled end-to-end demonstration from upload through scene hierarchy, cameras, manifest and appearance audit to approved AI change, render and separate verification outcomes | G0–G3 for demonstrated versions | Technical lead | BLOCKED |
| 2 · Commercial pilot MVP | G4 readiness review before exposure. Stage exit also requires authorised pilot task completion, measured quality, trust and unit economics | G0–G4 and applicable A13.8 approvals | Product | BLOCKED |
| 3 · Evidence-led expansion | Usage, compatibility and economic evidence justify each proposed extension. Re-run impacted gates on the expanded scope | Relevant G0–G4 proofs and new scope approval | Product | BLOCKED |

## Proof matrix

Master §15 defines the minimum proof. Example requirement and test IDs locate starting points. Review every applicable Must requirement and linked assertion, including manually mapped cases where traceability is incomplete. Accountable coordinators assemble evidence. Independent reviewers check results. G3 approval assignments are proposed pending explicit confirmation.

| Proof | Requirement anchors and minimum observable evidence | Owner | Blocking references | Approvers | Result |
|---|---|---|---|---|---|
| G0 · Import | REG-FR-008, REG-FR-009, ING-FR-009. Cover nine applications × two formats. Test every available route, record exact unavailable routes with justification, retain authorised fixtures, importer build, profile and diagnostics. Unavailable never counts as success. | Interoperability lead | AUD-C-02, AUD-H-15, ML-A10-02 | Interoperability Lead + QA | BLOCKED |
| G1 · Geometry | GEO-FR-005, GEO-FR-010, GEO-FR-012. Demonstrate immutable source and validated baseline, import fidelity, protected manifest, approved profile, detected deliberate mutations and no PASS on missing evidence. Include GEO-QA-101 through GEO-QA-105, negative controls and false-positive/negative results. | Geometry lead | AUD-C-01, AUD-C-03, ML-A10-01 | Geometry Engineering + QA + Product | BLOCKED |
| G2 · Rendering | RND-FR-008, RND-FR-010, RND-FR-011. Retain representative stills, limitations, reproducible profile, comparable candidate benchmark, latency, GPU memory and cost measurements. Include RND-QA-105. | Rendering lead | AUD-C-06, ML-A10-05, ML-A10-07 | Rendering Lead + Product + Finance | BLOCKED |
| G3 · AI control | AI-FR-005, AI-FR-006, AI-FR-011, AI-FR-013. Demonstrate grounded responses, typed proposal, forbidden-change denial, clarification, exact-version approval, stale rejection and rollback. Include AI-QA-101 through AI-QA-105. | AI lead | AUD-H-14, AUD-C-04, ML-A10-04 | Proposed Product + Engineering + Security + independent QA | BLOCKED |
| G4 · Pilot readiness | NFR-011, NFR-012, SEC-FR-014, BDS-FR-017. Demonstrate account and project isolation, phone/laptop continuity, registry, queue, downloads, reports, deletion including backups, security review, telemetry and controlled pilot rehearsal. | Product | AUD-H-19, ML-A10-06, ML-A10-08, ML-A10-09 | Founder + Product + Engineering + QA + Security as applicable | BLOCKED |

## Mandatory handoff and release checks

Master A13.8 applies independently of the five proofs. Each row requires the listed artefacts and approvals before the affected work advances. Where a numeric limit is undecided, record a versioned threshold, scope, method and authorised sign-off before evaluating results. Benchmark observations alone cannot set release policy.

| Gate | Threshold and evidence to attach | Evidence owner | Blocking references | Required approving roles | Result |
|---|---|---|---|---|---|
| Geometry assurance | Approved route-specific tolerance and normalization profile, labelled mutation suite, per-dimension results and demonstrated fail-closed verifier | Geometry lead | AUD-C-01, ML-A10-01 | Geometry Engineering + QA + Product | BLOCKED |
| Import eligibility | Approved loss severity and eligibility matrix, route-specific tests and registry review excluding unsupported claims | Interoperability lead | AUD-C-02, ML-A10-02 | Interoperability Lead + QA | BLOCKED |
| Canonical scene/API | Approved versioned schema, units and axes, identity and migration rules, payload contracts, status and error dictionary. Include SCN-FR-009 and SCN-FR-010 evidence. | Technical architect | AUD-C-03, AUD-C-04, ML-A10-03, ML-A10-04 | Technical Lead + Product | BLOCKED |
| Security/privacy | Approved threat model and worker isolation, region and subprocessors, encryption and keys, retention and deletion proof, consent and provider no-training terms. Include SEC-FR-008, SEC-FR-010 and SEC-FR-012. | Security owner | AUD-C-05, ML-A10-06 | Security/Privacy + Technical Lead + Founder | BLOCKED |
| Renderer/performance | Benchmarked renderer and versioned profiles, hardware capacity and concurrency envelope, measured P50/P95 against approved objectives and GPU cost ceiling | Rendering lead | AUD-C-06, AUD-H-07, ML-A10-05, ML-A10-07 | Rendering Lead + Product + Finance | BLOCKED |
| Design/brand | Approved identity, tokens, themes, components, screens, device matrix, accessibility criteria and visual regression results. Include BDS-FR-016 and BDS-FR-019. | Design director | AUD-H-08, AUD-H-10, AUD-H-11, ML-A10-09, ML-A10-10 | Founder + Design Director + Product + QA | BLOCKED |
| Pilot release | Zero unresolved Critical defects. Every required Must test has passing evidence. Obtain written paid or complimentary pilot decision, scope and dated approvals. Every permitted exception has authority and expiry. | Release QA lead | AUD-H-19, ML-A10-08 and all applicable open Critical items | Founder + Product + Engineering + QA + Security as applicable | BLOCKED |

## Work boundaries and decision records

- **Proceed within discovery scope.** Use synthetic or rights-cleared local fixtures, inert provider doubles, isolated schema and comparator experiments, mock queues and disposable design studies. Keep unvalidated results internal. Record failed and unavailable cases.
- **Hold pending approval.** No customer files, live provider transmission, paid GPU provisioning, deployment, production architecture commitment, compatibility publication or verified marketing claims. A synthetic proof cannot authorise customer processing. Obtain explicit human approval for external commitments and review the [approval matrix](approval-matrix.md).
- **Record each run.** Use the [evidence template](../../templates/test-run-evidence-template.md) for requirement and test IDs, unique run and fixture IDs, hashes, exact route and builds, versioned profiles, conditions, expected and observed results, logs, reviewer, date, defect and retest links. Preserve prior attempts. Record PASS only with complete evidence, PASS_WITH_WARNINGS for evidenced qualified outcomes, FAIL for observed violations, BLOCKED for unmet prerequisites and NOT_RUN for unexecuted checks. A warning never silently substitutes for a required pass.
- **Review exceptions.** Independent QA must challenge critical geometry, security and release evidence. Implementers cannot self-certify. Record a named authorised approver, rationale, affected scope, mitigation, residual risk, owner, expiry, retest and rollback trigger for each permissible waiver. Expired exceptions reopen the gate. No waiver bypasses A13.8 no-go conditions. No waiver is recorded here.
- **Prepare rollback before exposure.** Name an operations owner and support contact. Rehearse stop, containment and restoration to a known approved build and profile on controlled data. Monitor authorisation denials, import losses, verifier failures, queue retries, costs and deletion failures. On unsafe access, misleading verification or exceeded approved limits, stop affected delivery, quarantine outputs, withdraw affected registry claims, preserve authorised evidence and escalate. Preserve immutable baselines and deletion obligations. Require independent retest and renewed approval before resuming.
