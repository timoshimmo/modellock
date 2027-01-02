# MODELLOCK build log

Append dated, evidence-backed entries. Distinguish planned, implemented, tested and approved work.

## 2026-12-27 — Prompt 00

Installed kit 1.0 over the README-only baseline at `844b635`. Added the inventory,
source register, initial traceability and blocker registers, and [setup report](../docs/governance/setup-report.md).
All 18 supplied hashes passed. Checked 193 source ID pairs and recorded 10 handoff
decisions for review. No product implementation, test execution or approval is claimed.

## 2026-12-27 — Prompt 01

Indexed the Master and 13 feature documents and compared the compilation and revision archive.
The [specification index](../docs/requirements/README.md) covers 193 FR/NFR IDs, 293 test IDs
and 178 explicit links. [Verification](code_review/prompt-01.md) records documentary checks.
26 numbered requirements and 132 tests lack explicit links. Audit reconciliation remains open.

## 2026-12-27 — Prompt 02

[Reconciled](../docs/governance/audit-reconciliation.md) the 35 audit findings at ff7ee06.
Six are open, 28 partially resolved and one editorial issue resolved with evidence.
The 183 register rows retain overlapping source obligations. Independent reviews covered
the module clauses, audit references, gate thresholds and approval routes.

Python CSV/XML checks compared every audit title, severity and correction, reconstructed
all 24 module A5/D5 lists, checked all ten Master A10 rows and 15 design entries, and
validated 164 distinct requirement/test references, document links and the seven Master
approval combinations. All 19 registered hashes matched. The supplied manifest passed
18/18 via `grep -E '^[a-f0-9]{64} ' docs/product-source/SHA256-MANIFEST.md | sha256sum -c -`.
Original documents were unchanged. No product tests, waivers or release approvals.
Proceed only with bounded discovery under the [release gates](../docs/governance/release-gates.md).

## 2026-12-27 — Prompt 03

Documented [14 proposed architecture decisions](../docs/architecture/README.md),
nine diagrams, contract boundaries and separate founder decisions against cdd9592.
[Review evidence](code_review/prompt-03.md) records the specialist findings,
reference checks and diagram validation. No POCs, approvals, product changes or
blocker closures. The six Critical findings remain gating.

## 2026-12-27 — Prompt 04

Prepared [three provisional directions](../docs/design/README.md), the founder PDF,
a 19-screen interactive study, traceability, token candidates and design test plans.
[Review evidence](code_review/prompt-04.md) records 684 simulated layouts and
nine repeat captures. No founder choice, final assets, participant findings or
production design approvals were recorded.

## 2026-12-27 — Prompt 05

Prepared the [Stage 0 feasibility programme](../docs/stage-0/README.md) and
[review evidence](code_review/prompt-05.md). Nine work packages cover 18 route
cells, 41 fixture requests and proposed G0–G2 proofs. All trials remain NOT_RUN.
Stage 0 exit is blocked pending evidence and human decisions.

## 2026-12-27 — Prompt 06

Ran the [synthetic ingestion lab](../docs/stage-0/ingestion/README.md).
Standalone IFC4 controls passed their bounded checks. Blender FBX lost
environment, variant and camera state. [QA evidence](code_review/prompt-06.md)
covers repeat imports, screening controls and 17 untested routes. G0 and
publication remain blocked.

## 2026-12-28 — Prompt 07

Ran [canonical scene prototype 0.7.0](../docs/stage-0/scene/README.md).
Captured local IFC and FBX geometry, tested paired solids and compared a
typed graph, constrained OpenUSD and hybrid projections. [Review and replay](code_review/prompt-07.md)
include 14 unit tests and two responsive viewport checks. ADR-006 remains proposed.

## 2026-12-28 — Prompt 08

Implemented the [Strict Render geometry trial](../docs/stage-0/geometry/README.md).
Ran 38 labelled cases and three Blender evaluation controls. [Independent challenges](code_review/prompt-08.md)
led to indexing, UV, type and transform checks. The boundary sweeps exposed missed
small edits. G1 remains blocked pending calibration, evaluated job evidence and approvals.

## 2026-12-28 — Prompt 09

Ran [paired CPU rendering](../docs/stage-0/rendering/README.md) with two engines,
five views and two local profiles. [Checks](code_review/prompt-09.md) cover
capture replay, appearance, simulated queue faults and cost sensitivity.
ADR-010 remains proposed. G2 needs protected scenes, human review and approved GPU trials.

## 2026-12-28 — Prompt 10

[Stage 0 exit review](../docs/stage-0/exit-review.md) recommends HOLD.
Four bounded criteria passed, ten failed and no exception was granted.
[Replay evidence](code_review/prompt-10.md) records reproduced losses,
missed small edits and exact FX02 pixel matches. Human approval remains absent.

## 2026-12-28 — Stage 0 remediation R1 and Prompt 10 repeat

[Five controlled passes and nine failures](../docs/stage-0/remediation.md).
IFC ancestor evidence closed criterion 07. [New trials](code_review/remediation.md)
pinpointed camera drift, tested exact geometry comparison, reproduced a filesystem
isolation failure and fenced an interrupted local verification. Stage 1 stays on hold.

## 2026-12-28 — Stage 0 remediation R2 and Prompt 10 repeat

[New restricted inspection](../docs/stage-0/remediation-r2.md) denied sibling
access on two generated controls. [QA challenges](code_review/remediation-r2.md)
exposed conversion false alarms and led to stricter local staging checks.
Five bounded passes and nine failures. Stage 1 remains on hold.

## 2026-12-29 — Stage 0 remediation R3 and Prompt 10 repeat

[Local VM imports](../docs/stage-0/remediation-r3.md) matched native controls.
[Validation](code_review/remediation-r3.md) challenged conversion evidence,
controller loss and private publication. Independent host validation remains
pending. Five bounded passes and nine failures keep Stage 1 on hold.

## 29 December 2026 · Stage 0 remediation R4

From 607dabd, added [licensed route evidence](r4/README.md), paired original Blender controls, headless Bonsai IFC4, custom conversion and packaged FBX results, plus a rights metadata rehearsal. [Review and replay](code_review/remediation-r4.md) supplements frozen prior registers. [Prompt 10](../docs/stage-0/remediation-r4.md) retains HOLD with five bounded passes and nine failures. Independent host validation remains pending. Next obtain an operator-attested commercial build, exporter and fixture permissions before any new route trial.

The clean staged suite passed 140 tests with native replay enabled. Ruff, source manifests, gate and evidence checks and whitespace checks passed. A third fresh paired run matched the frozen observations and custom IFC bytes, with new native GUIDs checked against the author. The comparator rejected ten injected digest changes across the five stable outputs of each case.

## 30 December 2026 · Stage 0 remediation R5

From c95c785, advanced local VM imports, signed conversion checks, paired CPU camera and coat controls, separate private publication processes and a local custody rehearsal. Added [external validation](../docs/stage-0/external-validation-r5.md), source joins and a pending decision queue. [Review](code_review/remediation-r5.md) and [Prompt 10](../docs/stage-0/remediation-r5.md) retain HOLD pending witnessed evidence, external measurements and human decisions. No outstanding source register item promoted.

Clean staged replay with native checks enabled passed 170 tests including 30 R5 methods. Source digests, retained evidence, trace and queue regeneration, review links, Ruff and whitespace checks passed. Live local guest, route, browser, geometry and CPU replays are recorded in the review. No signed exit approval or budget authorization received.

## 30 December 2026 · R6 programme A

From 6767318, prepared [Revit metadata checks](r6/revit/README.md), vendor references, paired authoring controls and private revocation ordering tests. [Review](code_review/remediation-r6.md) and [Prompt 10](../docs/stage-0/remediation-r6.md) retain HOLD. Operator evidence absent, all four Revit fixture requests NOT_RUN, independent host validation pending. No scope or governance promotion.

The clean staged archive passed 189 tests including 19 new methods, with native replay enabled. Source and evidence checks, Ruff, local links, decision consistency and whitespace passed. Additional CLI probes rejected blank, absent and swapped reviews. Complete synthetic metadata reached REVIEW_ONLY with intake still blocked.

## 30 December 2026 · R7 local engineering

From 7aeaf0e, added Blender/Bonsai room trials, separate texture transport, oriented surface and precision checks, repeated CPU renders and interrupted verification. [Review](code_review/remediation-r7.md) and [Prompt 10](../docs/stage-0/remediation-r7.md) retain HOLD. Commercial coverage, independent host validation, human approvals and GPU economics remain pending. No change to authorized intake or publication.

Clean archive with native replay enabled passed 213 tests, including 24 new R7 methods. Source digests, replay checks, local links, Ruff and whitespace passed. Final FBX and standalone texture replays matched stable observations. The IFC-backed render matched the CPU plate and frame evidence. These checks provide no approval for delivery.

## 30 December 2026 · Stage 0 R8

From adbd8b9, repeated two CPU renderers at two sample counts, recorded raw frames, tested projected bench visibility and material readback, and rehearsed masked scoring. [Review](code_review/remediation-r8.md) and [Prompt 10](../docs/stage-0/remediation-r8.md) retain HOLD. Revit, independent isolation, calibrated appearance, human review, GPU costs and signed decisions remain open.

Clean archive passed 230 tests including 17 new R8 methods. Native replay, VM comparisons, both material readbacks, EXR report regeneration, source and evidence digests, local links, Ruff and staged whitespace checks passed. No human review scores were supplied.

## 30 December 2026 · Stage 0 R9

From 1d7ccbe, measured filtering against disjoint seeds, exercised shader readback around live renders, compared point-light transfer with analytic radiance and challenged imported camera state. [Engineering review](code_review/remediation-r9.md) and [Prompt 10](../docs/stage-0/remediation-r9.md) retain HOLD. No production filter, licence grant or delivery approval.

Clean archive passed 250 tests including 20 new R9 methods. Native replay, live CPU shader and lighting trials, both detail comparisons with OIDN and offline, camera replay, source and evidence digests, local links, Ruff and whitespace checks passed. Private replay matched after the startup retry. Retain R8 while human scoring, independent administration and GPU validation remain pending.

## 30 December 2026 · Stage 0 R10

From bc11cc3, tested five paired preview views, off-camera illumination, glass response, FBX projection settings and accepted stop requests through interrupted commits. [Review](code_review/remediation-r10.md) and [Prompt 10](../docs/stage-0/remediation-r10.md) retain HOLD. No new licence, commercial import, spending or delivery authority.

Clean archive passed 273 tests including 23 new R10 methods. Native replay, fresh FBX and glass trials, interruption recovery, original EXR report regeneration, source and evidence digests, local links, Ruff and whitespace checks passed. Human scoring, licensed coverage, independent host verification and GPU validation remain pending.

## 30 December 2026 · Stage 0 R11

From a2a21e1, extended paired previews, tested a warm camera switch, rendered FBX camera labels, challenged large textures and rehearsed blinded review. [Engineering review](code_review/remediation-r11.md) and [Prompt 10](../docs/stage-0/remediation-r11.md) retain HOLD. No new approval, external project, spending or delivery authorization.

Clean archive passed 301 tests including 28 new R11 methods. Native replay, fresh camera frames, texture and warm-view trials, review packet regeneration, preview replay from original EXRs, evidence manifests, local links, Ruff and whitespace checks passed. Independent engineering review recomputed all ten PNG comparisons and retained HOLD. Human review remains pending.

## 30 December 2026 · Stage 0 R12

From b5c72b0, ran full-raster FX04A diagnostics, two native high-sample region pairs, exact tagged EXR round trips and analytical camera challenges. [Engineering review](code_review/remediation-r12.md) and [Prompt 10](../docs/stage-0/remediation-r12.md) retain HOLD. No human scoring, commercial access, GPU spend or release approval.

Clean archive passed 323 tests including 22 new R12 methods. Native replay, EXR and PNG regeneration, both crop records, camera witness replay, historical bridge comparisons, source and evidence hashes, local links, Ruff and staged whitespace checks passed. The independent reviewer reproduced the seed 813 measurements. No human signoff or Final-profile decision.

## 30 December 2026 · Stage 0 R13

From 95e4e86, rendered FX04A in 24 native 128-sample Mitsuba tiles, checked three further regions per engine, archived 30 worker records and replayed R12 lineage. [Engineering review](code_review/remediation-r13.md) and [Prompt 10](../docs/stage-0/remediation-r13.md) retain HOLD. No licensed intake, GPU spend or human approval.

Clean archives passed 345 tests (323 inherited and 22 new). The two readiness timeouts documented in the review cleared on rerun without limit changes. R13 worker replay reproduced the EXR, PNGs, region pixels, measurements and readback archive exactly. Historical replay matched four renders with zero changed channels, both bridge files, 38 geometry reports and two manifests. Phone and laptop browser checks, source and evidence hashes, local links, Ruff and staged whitespace passed. Prompt 10 retains five bounded passes, nine failures and no conditional passes.

## 31 December 2026 · Stage 1 prompt transition

Moved the active plan to [Prompt 11](../docs/stage-1/README.md) by user direction. Retained R13 evidence and its nine open criteria. Identified R7-FX02-relative-1 as a candidate negative control. No product test or release decision was made.

## 31 December 2026 · Prompt 11 local synthetic prototype

From 0c22186, recorded the user's limited architecture approval in [ADR-015](../docs/architecture/adr/ADR-015.md). [Implementation map](../docs/stage-1/README.md), [QA review](code_review/prompt-11.md) and [report](stage1/evidence/report.json). The automated test approved a sage tint on Atrium 01, matched geometry, camera and appearance, reopened the project and reverted. The R7 control stayed blocked. Human acceptance of test controls and the Stage 0 engineering holds remain open.

In clean staged archives, `bash harness/stage1/check.sh` passed 8 policy/store, 4 importer and 7 render/verification tests plus Chromium 156 phone and laptop flows, source and evidence digests, two replays, 21 trace pairs and local links. The fresh image reproduced all decoded pixels. `ruff check prototype harness/stage1`, `ruff format --check prototype harness/stage1` and `git diff --cached --check` passed. Additional regression checks passed via `python -B harness/code_review/check_prompt_05.py`, `python -B harness/code_review/check_prompt_06.py`, `python -B -m unittest discover -s harness/labNN -q` for 07–09, `python -B harness/lab10/check.py` and Lab 10 and R2–R13 evidence manifests. These included 61 additional tests. No production gate changed.

## 31 December 2026 · Prompt 12

From 0bd8687, implemented [local conversation and version-bound approval](../docs/stage-1/conversation.md). [Independent QA findings](code_review/prompt-12.md) led to checked-result reuse, detached planner context and recovery without invoking a provider. The operator in this demonstration was browser automation. Local controls do not change production approval or the Stage 0 findings.

Clean staged archive passed `bash harness/stage1/check.sh` (21 workflow and dialogue tests, 4 importer tests, 7 renderer tests, labelled [metrics](stage1/ai/eval/metrics.json), 30 source pairs, hashes, history and image replay, Chromium phone/laptop, restart and rollback). Fresh sage pixels matched Prompt 11 exactly. All 80 labelled turns matched, 79 IDs resolved and 192 invalid plans were denied. Help classification matched 14 of 16 and could not grant permission. Repeated the original Prompt 11 suite at 0bd8687. `ruff check prototype harness/stage1`, `ruff format --check prototype harness/stage1` and `git diff --cached --check` passed. Additional checks passed via `python -B harness/code_review/check_prompt_05.py`, `python -B harness/code_review/check_prompt_06.py`, `python -B -m unittest discover -s harness/labNN -q` for 07–09, `python -B harness/lab10/check.py` and Lab 10 and R2–R13 manifests. These included 61 regression tests.

## 31 December 2026 · Prompt 13

From 05ba752, implemented [render jobs, independent scene checks and saved revisions](../docs/stage-1/rendering.md) for the single-owner synthetic room. [Review findings](code_review/prompt-13.md) led to frozen admission records and recovery tests. Automated approvals produced sage and clay diagnostic stills from one locked camera. The Stage 0 hold, human visual acceptance, production renderer and Final approval remain open.

The [validation log](stage1/stills/validation.txt) records the clean staged run of `bash harness/stage1/check.sh` with 42 workflow, 4 importer and 10 renderer tests, fixture and evidence hashes, unchanged Prompt 12 metrics, 47 source pairs, two verified revisions and exact decoded RGB on fresh renders. `python -B -m harness.stage1.recovery` passed phone cancellation and recovery with one completion on the second attempt. Also replayed the original Prompt 12 suite at 05ba752. `ruff check prototype harness/stage1`, `ruff format --check prototype harness/stage1` and `git diff --cached --check` passed. Prompt 05 and 06 checks, Labs 07–09, Lab 10 and evidence manifests through R13 passed, including 61 earlier regression tests. Prompt 14 remains a separate review.

## 1 January 2027 · Prompt 14

[Stage 1 exit decision](../docs/stage-1/exit-review.md) on 5c93cb2 recommends **FAIL for Stage 2 entry**. Four criteria passed, four passed with warnings and five failed. [Six specialist reviews](code_review/prompt-14.md) identified missing manifest facts, incomplete source audit, gaps in failed verification evidence and output quality checks, incomplete provenance and a queue recovery defect. Human decision pending. No application code, historical gate result, compatibility claim or product approval changed.

The [validation log](stage1/exit/validation.txt) records `bash harness/stage1/check.sh` (56 workflow, import and renderer tests, repeated AI metrics, browser comparison and 47 source pairs), `python -B -m harness.stage1.recovery`, `ML06_DEPS=/tmp/ml07deps bash harness/stage1/exit/regression.sh` (61 earlier tests and inherited manifests) and `bash harness/stage1/exit/probes.sh` (four additional unit tests plus appearance, recovery and UX challenges). The 121 passing test cases include bounded controls. The fault challenges reproduced open defects. `python -B -m harness.stage1.replay harness/stage1/exit/run` verified the new archive. Both decoded images matched Prompt 13. The review checker cross-references 26 requirement/test pairs, all six unresolved Critical items and 18 route cells. Reproduction commands and limitations are in the review record.

## 1 January 2027 · Stage 1 R1 and Prompt 14 repeat

[Retest and decision](../docs/stage-1/remediation-r1.md) from 587bea9. The five earlier failures now have passing local controls. The thirteen demonstration criteria total five PASS and eight PASS_WITH_WARNINGS. **FAIL for Stage 2 entry** pending G0–G3 evidence, approvals and human review. No customer use, external operator run or Final approval.

[Six independent challenges](code_review/stage-1-r1.md) drove a new protected inventory and audit, per-axis failure receipts, blank and repeated-row checks, report and import references, clarification links, observed expiry and sequence-based recovery. The [execution log](stage1/r1/validation.txt) covers 53 workflow, 10 importer, 15 renderer, 61 earlier regression and three independent geometry tests. Both renders reproduced the original decoded pixels. CPU rendering, restart, phone cancellation, recovery, bidirectional lookup, scene replay and corrupted live and historical preview checks succeeded in Chromium. Physical devices and separately administered hosts remain untested.

Ran the component commands of `bash harness/stage1/check.sh` in clean archives, including `python -B -m unittest discover -s prototype/{suite} -v` for tests, importer and render, the AI metric comparison, `python -B -m harness.stage1.browser` with a fresh output directory, `python -B -m harness.stage1.recovery` and the archived replay and R1 probes in the review record. Ran `ML06_DEPS=/tmp/ml07deps bash harness/stage1/exit/regression.sh`, `ruff check prototype harness/stage1`, `ruff format --check prototype harness/stage1`, source and evidence hash verification and `git diff --cached --check`. The historical negative probes remain paired with checkout 587bea9.

## 2027-01-01 — Stage 1 remediation R2 and Prompt 14

The [R2 plan](build/stage-1-remediation-r2.md) covered all eight warnings at bc7a515. The [review matrix](../docs/stage-1/remediation-r2.md) preserves the 26 requirement and QA pairs. Changes include upload header checks, versioned exchange and camera facts, actual panel asset loss trials, planner and response controls, tint-bound RGB references, field-level lineage errors and local claim deadlines. The [private return kit](stage1/r2/external/README.md) reconciles A–F without dispatch. A and B remain blocked. C–F await predecessor records.

[Independent review](code_review/stage-1-r2.md) found defects during implementation, including acceptance of an incorrect render. The corrected publisher denied substitution. The [validation log](stage1/r2/validation.txt) includes 185 passing test cases across 60 workflow, 14 importer, 16 renderer, 11 AI and panel, six packet, 14 inherited handoff, 61 Stage 0 regression and three geometry tests. Additional checks covered eight CPU raster cells, Chromium on two emulated screen sizes, restart, cancellation, replay and the empty return path. Local AI matches were 40/46 with zero false proposals. No release threshold changed.

Five local passes and eight passes with warnings. **Stage 2 entry — FAIL.** Original Critical items, decision handoffs and Stage 0 holds remain. No human approval, registry promotion or waiver. Next work is private review of the authorised Revit pair and independently administered isolation evidence when available.

## 2027-01-01 — Stage 1 remediation R3 and Prompt 14

[Plan](build/stage-1-remediation-r3.md) at bd9549c. [Decision matrix](../docs/stage-1/remediation-r3.md) retains 26 source and QA pairs. R3 restricts worker readback and PNG metadata, measures nested FBX transformations, two cameras and shared slot assignments, and binds the new grammar to a separate approval policy version. Local rehearsals cover detached receipts and worker loss across two processes. No external processing, approvals or registry promotions.

[Six independent reviews](code_review/stage-1-r3.md) challenged the local evidence. The [validation log](stage1/r3/validation.txt) records 219 passing test cases across 69 workflow, 14 importer, 16 renderer, 18 service, panel and private handoff, 14 inherited handoff, 24 nested FBX, lease and custody, 61 earlier stage and three geometry checks. Chromium, replay, recovery, PNG comparisons and metric checks also passed. The 46/46 service matches include six known misses used in development. Original help performance is unchanged.

**Stage 2 entry — FAIL.** Five bounded passes and eight warnings. Keep independent isolation and Revit access pending. The next external step is controlled review of [paired licence and operator records](stage1/r2/external/README.md). Retain R2 stores with bd9549c and use a fresh R3 store. Human approval is required before advancement.

## 2027-01-01 — Stage 1 remediation R4 and Prompt 14

[Plan](build/stage-1-remediation-r4.md) at c65561c. [Six independent reviews](code_review/stage-1-r4.md) challenged the restore, worker, approval, verification and UX boundaries. R4 handles dispatch failures across SQLite contention, cleans up same-group helpers, rejects ambiguous stored inputs and verifies report bytes before display. Separate local trials checked both captures and durable single-use receipts across verifier restarts.

The [validation log](stage1/r4/validation.txt) records 251 passing automated cases across 77 workflow, 14 importer, 16 renderer, 18 service, panel and handoff, 14 prior handoff, 24 BIM, lease and custody, 24 new language, capture and ledger, 61 earlier stage and three geometry tests. Both CPU stills matched their RGB references. The [blind evaluation](stage1/r4/language/README.md) reproduced 60 refusals. No requested tint received a proposal and no question received an answer decision. Suggested drafts still require manual sending and approval. The [exit matrix](../docs/stage-1/remediation-r4.md) records five local passes, seven warnings and one High failure. Stage 2 entry FAIL. Human approval, Revit and independent external validation remain pending.

## 2027-01-01 — Stage 1 remediation R5 and Prompt 14

[Plan](build/stage-1-remediation-r5.md) at 7101eca. R5 updates the local English grammar, independent plan validation, refusal routing, missing-target drafts and archive checks. Original prompt bytes and the active scene version remain bound to each proposal. Use a separate R5 store.

[Paired evaluation](stage1/r5/README.md) compared two independent synthetic authors against the frozen R4 and R5 builds. Correct proposals rose from 1 to 10 out of 23 distinct requests. Eleven of 12 answers matched minimum facts, but only one of 12 ambiguities received clarification. All 48 non-proposal cases avoided proposals. A [separate challenge](stage1/r5/check.py) found a false proposal on a prediction question. It remained pending.

[Six reviews](code_review/stage-1-r5.md) and [validation](stage1/r5/validation.txt) cover 265 passing automated cases across 85 workflow, 14 importer, 16 renderer, 18 service, panel and handoff, 14 prior handoff, 24 BIM, lease and custody, 30 language, capture, ledger and scoring, 61 earlier stage and three geometry tests. Passing tests reproduce known misses. Both CPU stills matched decoded RGB references. [Prompt 14](../docs/stage-1/remediation-r5.md) retains five bounded passes, seven warnings and one High failure. Stage 2 entry FAIL. Human approval, Revit and independent external validation remain pending.

## Stage 1 R6 · 2 January 2027 UTC

[Plan](build/stage-1-remediation-r6.md) · [Independent review](code_review/stage-1-r6.md) · [Exit decision](../docs/stage-1/remediation-r6.md)

Room grammar and approval policy v4 preserve question framing and restrict clarification carryover. The editor distinguishes inspection from a proposed target and reconstructs split requests on revision. Keep bb6e7e4 and its R5 store separate. The [paired trial](stage1/r6/README.md) measured distinct edit recognition at 12/22 versus 6/22 and clarification at 10/12 versus 3/12. Answer checks fell from 9/9 to 8/9. Independent advice and object-reference failures keep AI-FR-004/011 open.

[Component validation](stage1/r6/validation.txt) covered 274 passing tests including 90 workflow, 14 importer, 16 renderer, 18 service, asset and handoff, 14 earlier handoff, 24 BIM, lease and custody, 34 language, capture, ledger and scoring, 61 prior stage and three geometry cases. Both CPU stills reproduced. Prompt 14 retained five local passes, seven warnings and one High failure. Stage 2 entry FAIL. Human decision, Revit access and independent validation remain pending.
