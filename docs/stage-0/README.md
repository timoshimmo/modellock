# MODELLOCK by Echiche · Stage 0 feasibility programme

**Current decision · 30 December 2026.** [R13 tiled rendering and exit review](remediation-r13.md) retains HOLD. [Programme A](../../harness/r6/revit/README.md) awaits operator evidence. Independent host validation remains pending. [R12](remediation-r12.md), [R11](remediation-r11.md), [R10](remediation-r10.md), [R9](remediation-r9.md), [R8](remediation-r8.md), [R7](remediation-r7.md), [R6](remediation-r6.md), [R5](remediation-r5.md), [R4](remediation-r4.md), [R3](remediation-r3.md), [R2](remediation-r2.md), [R1](remediation.md), the [first review](exit-review.md) and original plan below are historical snapshots.

**Planning checkpoint · 27 December 2026 · baseline 3c9086e.** [Prompt 05](../../prompts/05-stage-0-program-plan.md) asks whether a controlled Mode A workflow can preserve an imported model and locked view through a reversible appearance edit and produce a credible still at a measurable cost. The answer is open. All trials are NOT_RUN. Stage 0 exit and Stage 1 entry are **BLOCKED**.

Start with the [access inventory](access.md) and the [corpus brief](corpus.md). Nine applications have 18 unresolved IFC/FBX cells. Blender and an exporter package are present locally. No route has been exercised, no fixture has been admitted and no GPU is visible here. The first useful milestone is one rights-cleared geometry and interior pair on one confirmed path, independently reimported inside a reviewed boundary. Expand across all builds and routes before drawing compatibility conclusions.

## Work breakdown and decision points

Interoperability coordinates the programme. The Principal Architect integrates proposed contracts. QA controls the independent oracle, reruns and evidence index. Role assignments below need named people. Open a work package only when its inputs exist. Review each batch before scheduling the next one. Do not estimate a calendar finish until seat availability, lab capacity and trial limits are confirmed.

| Prompt and experiment | Lead and inputs | Work and evidence needed to advance | Main risk and response |
|---|---|---|---|
| 06 · E01 | BIM Interoperability, build shortlist and operator access | Expand [route records](route-access.csv), collect settings, rights, author inventories and hashes. Require two scene classes per actual path or evidence of unavailability. | Missing access looks like missing support. Track unknowns separately. |
| 06 · E02 | Security and SRE, reviewed image, storage and synthetic FX07 | Witness [containment controls](lab.md), record every limit, rejection and cleanup. Repeat independently without escape or persistent state. | A parser can compromise its host. Stop the lane on any boundary breach. |
| 06 · E03 | Import Engineering, E01 per path + E02 | Produce paired import audits and proposed eligibility under the [lab protocol](lab.md). Require reproducible identities, explicit losses and safe denial on uncertainty. | Separate exporter loss from adapter loss using two inventories. |
| 07 · E04 | Scene Engineering, E03 candidates | [Canonical mapping](scene-and-verification.md#e04), coordinate round trips and identity diffs. Require stable, explained mappings on repeats. | Preserve ambiguous or lost facts and block dependent claims. |
| 07–08 · E05 | Scene Engineering and deterministic execution owner, E04 controls | [Seal baseline and manifest](scene-and-verification.md#e05), replay approval, edit and restore. Verify unchanged protected data and rejection of stale requests. | Isolate sibling versions to detect unwanted shared writes. |
| 08 · E06 | Geometry Engineering, E05 and independent labels | [Compare controls and mutations](scene-and-verification.md#e06). Retain per-dimension verdicts and error counts. Require detection of prohibited changes and zero unsupported verified passes. | Hold back unseen cases to detect overfitting. Recheck actual evaluated inputs during E07. |
| 09 · E07 | Rendering and Materials, E05, E06 controls and reviewed engine terms | [Pair Cycles and LuxCoreRender](benchmark.md) on frozen views. Require matched outputs, independent quality scores, recorded limitations and E06 evidence per scored still. | A convincing still can hide changed geometry. Exclude unverified outputs from accepted counts. |
| 09 · E08 | SRE and Finance, E07 profiles and written resource limits | [Measure capacity and economics](benchmark.md). Reconcile telemetry, retries, concurrency, spend and teardown. Require comparable cohorts and a justified operating range or record a gap. | Cap total commitments and stop on unreliable metering. |
| 10 · E09 | Independent QA and Product, sealed E01–08 packets | Repeat critical cases on clean workers and submit the [exit matrix](exit-review.md). Require reproducible evidence and all applicable decisions. | Prevent self-certification through separate authors, reviewers and approvers. |

Run E01 discovery alongside E02 preparation. E02 uses separately cleared lab controls. Progress per route through E03–06 while other seats are pending. Synthetic comparator development and queue simulation may proceed offline after their own controls are ready. E06 first checks labelled copies, then consumes E07 captures before G1 closes. E08 cloud work waits for separate permission. Missing routes or measurements stay visible at E09.

## Evidence and coverage

[Coverage map](coverage.csv) contains 171 planned links across 101 distinct requirements and 134 test IDs. Filter by experiment, join requirements to [acceptance criteria](../requirements/requirements-traceability.csv) and tests to [scenarios](../requirements/test-inventory.csv). A source pair reproduces a [registered link](../requirements/requirement-test-links.csv). Requirement-only rows identify cross-cutting constraints. Scenario-only rows are proposed experiment assignments without an inferred requirement pairing. Repeated IDs serve different experiments.

Attach a [run record](run-record.md) for each attempt and state exactly which assertions were exercised. Simulated policy, registry, queue or billing checks cover only the relevant boundary. Full account, UI, AI, payment and pilot flows remain later work. Neither this map nor the [fixture catalogue](fixture-catalogue.csv) changes source test status. Use Master v1.3 §§6.3, 7, 15, A8 and A13 via the [source register](../governance/source-document-register.csv) and the [release gates](../governance/release-gates.md).

## Human decisions requested

| When | Decision and required record |
|---|---|
| Before acquisition | Founder and Product nominate operators and independent reviewers, build ranges, priority route and permitted files. Engineering and qualified licence reviewers confirm seats, SDKs, automation, conversion, asset and redistribution rights. |
| Before parsing | Security/Privacy and Technical Lead record the isolation boundary, hard limits, evidence custodian, access, region, retention, deletion and incident owner. Confirm founder approval where required. |
| Before scoring | Interoperability and QA freeze loss and eligibility rules. Technical Lead and Product record provisional schema scope. Geometry, QA and Product agree route tolerances, holdouts and error criteria. Rendering, Product and Finance freeze quality, performance and cost targets before seeing results. |
| Before any paid or external service, including free trials | Obtain explicit written founder authorization and Finance, Security/Privacy, Technical Lead and applicable legal review. Specify provider, terms including no training, data and transfer rights, region, account, operator, resource and concurrency limits, GPU-hours, currency and total cap, start and expiry, monitoring, stop authority and teardown evidence. Missing approval means no dispatch. |
| Before production commitments | Apply the [approval matrix](../governance/approval-matrix.md) and all [blocker register](../governance/blocker-register.csv) decisions. Revisit proposed ADRs with evidence. No engine, provider, tolerance, public claim, design direction or production contract is selected here. |

This checkpoint authorizes planning only. Subsequent local experiments are bounded, reversible and subject to the prerequisites above. No customer uploads, live billing, public registry changes or deployment. Prompt 04 studies remain subject to founder review.
