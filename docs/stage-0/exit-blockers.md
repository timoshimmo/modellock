# Stage 0 blocker and approval review

**E09 criterion 13 · FAIL. Recommend holding Stage 1 entry.** The [register](../governance/blocker-register.csv) at `5a28c45` names owners and approver roles on all 183 rows. It records 48 open, 134 partially resolved and one resolved with evidence (AUD-M-01, editorial). All six Critical findings are partially resolved. No waiver expiry is recorded. No signed approval packet for the applicable blockers was found. This advisory review changes no status.

Master v1.3 §6.3, §15 and A1 require repeatable, controlled feasibility evidence for import, geometry and rendering (G0–G2). An approval-controlled AI change through delivery is part of the **Stage 1 demonstration**. A commercial pilot, final brand system and payment integration are separate decisions. The current hold follows from missing Stage 0 proof even with controlled identities and no payment provider. See [release gates](../governance/release-gates.md) and [source versions](../requirements/source-document-register.csv).

## Critical findings and Master handoff decisions

Each row gives the next discriminating check. Closure also requires the full evidence in the linked register, independent review and the applicable [human approvals](../governance/approval-matrix.md).

| IDs | Evidence owner → required authorities | Gap and smallest useful next evidence |
|---|---|---|
| AUD-C-01 · ML-A10-01 | Geometry lead → Geometry Engineering, QA, Product | [Geometry trials](geometry/README.md) found small edits escaping numeric limits. Freeze tolerances and permitted error rates per build, challenge with withheld edits around each boundary and replay against evaluated protected geometry. GEO-FR-005, GEO-FR-010, GEO-FR-012. |
| AUD-C-02 · ML-A10-02 | Interoperability lead → Interoperability Lead, QA | [Route matrix](ingestion/evidence/matrix.csv) leaves 17 cells untested and none proven unavailable. Reconcile the lost active camera with an independent reader, then require the signed defect-to-eligibility matrix and repeatable, rights-cleared evidence for every available route or dated unavailable evidence. ING-FR-009, REG-FR-008. |
| AUD-C-03 · ML-A10-03 | Data architect and Technical Architect → Technical Lead, Product | [Scene 0.7.0](scene/README.md) supports provisional investigation. Review source identity on ambiguous re-import, coordinate conversion, migration and [projection losses](scene/comparison.md) before freezing contracts. SCN-FR-009, SCN-FR-010. |
| AUD-C-04 · ML-A10-04 | Platform lead and Technical Architect → Technical Lead, Product | [Logical interfaces](../requirements/api-service-inventory.csv) and lab schemas leave shared execution semantics open. Replay a stale revision and duplicate job through versioned payload, permission, error, event and retry contracts. Resolve Master A2 versus A13.2 approval vocabulary before integration. AI-FR-013, RND-FR-013. |
| AUD-C-05 · ML-A10-06 | Security lead and Technical Lead → Security/Privacy, Technical Lead, Founder | [Lab controls](ingestion/lab.md) cover restricted synthetic work. Obtain a witnessed isolation and cleanup test, threat model and approved processing scope. Region, keys, processors, no-training terms, holds and backup deletion require qualified review before applicable data access. SEC-FR-010, SEC-FR-014. |
| AUD-C-06 · ML-A10-05, ML-A10-07 | Rendering lead and Product → Rendering Lead, Product, Finance. Engineering and QA also required for SLOs | [CPU trials](rendering/README.md) lack protected mesh verification and measured GPU costs. First replay a common protected case to the same quality target. Obtain written trial authority before measuring GPU time, memory and reconciled spend. Validate representative cohorts against agreed limits before selecting profiles. RND-FR-008, RND-FR-010, RND-FR-011. |

**Deferred scope.** ML-A10-08 requires Founder, Product and Finance to record pilot terms before any commercial commitment. For ML-A10-09 and ML-A10-10, Product Design and the Design Director must obtain Founder, Design Director, Product and QA sign-off, plus Engineering on the component system. Require approved assets, supported device matrix, accessibility and visual test evidence before production UI. These decisions cannot substitute for G0–G2.

## Module review routing

IDs below group every occurrence in the register. For example, 001 A5 01–04 expands to ML-001-A5-01 through ML-001-A5-04. Keep repeated A5 and D5 decisions linked to the same evidence where applicable. The leads coordinate review. Each row’s specific approvers, licensing and legal obligations remain in force alongside Master A13.8. None of the groups has demonstrated complete approval.

| Module and suffixes | Coordinating leads | Required disposition |
|---|---|---|
| 001 A5 01–04, D5 01–04 | Identity, Backend, Privacy | Keep test accounts isolated. Resolve resource scopes and concurrent edits for the prototype. Review identity, export and deletion policies before customer access. |
| 002 A5 01–05, D5 01–05 | Ingestion, Security | Prove allowlist, limits, transfer recovery, scanner isolation and loss classification before expanding inputs. |
| 003 A5 01–05, D5 01–04 | Compatibility QA, Registry | Document corpus permissions and per-build validation rules. Require expiry, redaction and independent publication review before listing. |
| 004 A5 01–05, D5 01–05 | Scene architect, Workspace | Verify scene schema, axes, identities and visibility variants. Document supported devices separately. |
| 005 A5 01–06, D5 01–05 | Geometry assurance | Sign the baseline method, protected fields, exclusions and warning aggregation. Reproduce boundary and missing-evidence failures. |
| 006 A5 01–05, D5 01–05 | AI operation planning | For G3, freeze operations, evaluate uncertainty, revoke stale approvals and constrain tools. Review provider terms before transmission. |
| 007 A5 01–06, D5 01–05 | Materials and graphics | Prove map scale, PBR scope, colour, output and UV policy with permitted assets and a reviewed quality rubric. |
| 008 A5 01–06, D5 01–06 | Rendering and GPU | Measure capacity, memory, latency and cost by candidate profile. Review engine, hardware and formats before adoption. |
| 009 A5 01–05, D5 01–05 | Technical Lead, Security | Bind outputs and reports to exact attempts. Define delivery expiry, retention and deletion before release. |
| 010 A5 01–04, D5 01–04 | Product, Finance | Capture usage without billing. Resolve allowance and failure treatment before pilot. Provider and tax decisions apply only to paid scope. |
| 011 A5 01–06, D5 01–05 | Operations, Analytics, Security | Define evidence telemetry and alert ownership. Restrict support grants and review event retention before live monitoring. |
| 012 A5 01–07, D5 01–06 | Security, Privacy | Document jurisdiction, threat controls, incident response, retention, encryption and processor approvals. |
| 013 A5 01–06, A6 01–09 | Founder, Product, Design Director | Keep studies provisional through documented concept selection, licensed assets, theme, accessibility and handoff review. |

## Decision record needed

Use [coverage](coverage.csv) to locate planned assertions, then join each relevant PRD and test to an actual run ID, fixture digest, build, profile, scope, result, limitations and independent review. Do not convert planned mappings or local unit-test success into product acceptance. Record the named approver, date, evidence digest and decision per applicable blocker. A permissible exception needs explicit scope, residual risk, controls, owner, expiry and retest. No exception can imply a test pass or override a mandatory no-go condition. Reopen the entry review after the essential evidence is supplied. Only the designated humans may authorise Stage 1.
