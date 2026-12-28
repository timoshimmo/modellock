# E07 and E08 · Stage 0 rendering benchmark plan

**Proposed protocol only.** No engines, profiles, thresholds, providers or spend approved. See the [Prompt 09 CPU screen and outstanding GPU work](rendering/README.md) for execution and deviations. Follow [ADR-010](../architecture/adr/ADR-010.md) for adapter and job boundaries, [ADR-013](../architecture/adr/ADR-013.md) for metering and [ADR-014](../architecture/adr/ADR-014.md) for capacity and cost.

| Experiment | Responsible and independent review | Trace |
|---|---|---|
| E07 · Adapter interchange and visual fidelity | Rendering Lead with Materials Engineering. Independent graphics and architectural reviewers, Geometry Engineering and QA | Master §15 G2, OD-005, OD-007, MAT-FR-001 through MAT-FR-014, MAT-QA-101 through MAT-QA-105, RND-FR-001 through RND-FR-005, RND-FR-008, RND-FR-010, RND-FR-011, RND-QA-101, RND-QA-105, GEO-FR-010, GEO-FR-011, VER-QA-104 |
| E08 · Throughput, cost and recovery | SRE and Rendering Lead with FinOps. Independent QA, Security and Finance review | OD-006, OD-010, OD-012, RND-FR-006 through RND-FR-009, RND-FR-012 through RND-FR-014, RND-QA-102 through RND-QA-104, BILL-FR-009 through BILL-FR-011, BILL-QA-103 through BILL-QA-105, ADM-QA-104 |

## Admission and limits

Begin with local, offline synthetic fixtures and an isolated, resource-limited test worker. Use only rights-cleared, hashed inputs with documented provenance. Require a frozen canonical version, camera, protected manifest, import audit and fixture-specific expected outcomes before scoring. Missing verifier support permits an explicitly unverified adapter exercise only. Raw scene ingestion belongs in the parser sandbox.

Record exact Cycles and LuxCoreRender builds and dependencies. Obtain review of Blender GPL integration and redistribution, LuxCoreRender standalone or binding licence, unattended execution, GPU drivers, container redistribution, codecs, HDRIs, material maps and rights to share review images. Quarantine any unsupported or unlicensed input. Use a synthetic missing-rights flag for denial testing. Disable scripts, remote asset fetches and unapproved plugins. No customer data or third-party uploads.

E08 starts with a local queue simulator. Before any external service or paid trial require written authorization naming provider, region, account, resource types, run window, maximum GPU-hours, all-in monetary cap and currency, authorized data, operator, teardown owner and expiry. Require Security/Privacy clearance, applicable contract review and a dated price sheet. No authorization means no provisioning. Configure independent shutdown, deny autoscaling beyond the trial pool, reserve teardown costs and verify resource deletion and final billing.

## E07 · Paired experiment

| Fixture | Controlled comparison | Challenge branch |
|---|---|---|
| FX01 | Geometry-only scene, neutral material, known dimensions and locked projection | Detect a changed transform or camera independently of image appearance |
| FX02 | Rich interior, calibrated patches, reflections, transmission and indirect illumination | Missing UV, physical scale mismatch and normal-map convention |
| FX03 | Site exterior, sun, sky, distant details and off-camera shadow casters | Verify stable framing, exposure and retained off-camera contributors |
| FX04 | Asset stress, large texture sets, many lights and multiple cameras | Switch to a second fixed view, invalidate stale cache and reject silhouette-changing displacement |

Freeze one primary view per fixture and one extra FX04 view. Provide the same read-only scene, protected manifest, approved reversible overrides, asset hashes and camera parameters to both adapters. Capture evaluated object IDs, transforms and camera data for independent verification, plus warnings, unsupported features, image hash and report lineage. Refuse silent remapping, missing assets and unapproved substitutions. Record source versus translated channel type, colour space, UV set, physical scale, normal orientation, roughness, metallic, opacity, emission, IOR and light units.

Proposed comparison settings are experimental only. Use a common 16:9 reference frame, fixed lighting, documented common linear colour space, pinned view transform, fixed exposure and opaque output. Freeze equivalent path-depth settings where supported. Disable adaptive sampling and denoising in the comparison arm.

| Profile | Proposed dimensions | Samples per pixel | Output probe |
|---|---|---|---|
| Quick Preview | 640 × 360 | 16 | Tagged 8-bit sRGB PNG |
| Final candidate | 1920 × 1080 | 128 | Half-float linear OpenEXR with colour metadata and a consistently transformed review PNG |

A local Final candidate is a laboratory image only. Final product delivery remains cloud-authoritative. Interactive Inspection and Review presets remain open. Check file headers, dimensions, colour metadata, camera, scene and historical profile linkage. Preserve old profile parameters after changing a copy. Mark unsupported settings explicitly. Equal sample counts do not establish equal visual quality.

1. Test one CPU smoke render per engine on FX01 before the full matrix. Freeze fixture hashes, adapter versions, host limits, worker image, seeds, camera and cache policy. Randomize engine order within each pair using a logged seed.
2. Run five views × two engines × two profiles × three paired repetitions, at most 60 scored local attempts plus two smoke attempts. Start each repetition from the same clean process state. Use one shared seed per pair where supported. Report unsupported seed controls. Keep negative probes separate, one per declared challenge per engine, no automatic retry. Predeclare time, RAM and disk limits before launch.
3. Two independent reviewers inspect blinded pairs at the same display transform and zoom. Score material and UV fidelity, lighting and shadow plausibility, reflection and transparency, detail and noise, and colour consistency separately. Use 0 for unusable, 1 for major visible defect, 2 for minor defect and 3 for no observed defect against the fixture reference. Record annotated examples, disagreements and adjudication. Preserve all scores and limitations. No average can erase a protected-scene failure.
4. Compare quality at matched settings. For a later time-to-quality comparison, preregister a rubric target and bounded sampling ladder with Product and QA. Record the first qualifying setting or failure to qualify. Submit any extra runs for separate budget review.

Keep import fidelity, geometry, camera and appearance outcomes distinct. Check baseline and evaluated data through the independent verifier. A successful image, reviewer score or pixel comparison never proves preserved geometry. Missing evidence stays unresolved and excludes verified delivery.

## E08 · Capacity and recovery

After E07 establishes comparable adapters, propose AWS EC2 G6 and Google Cloud G2 on matched NVIDIA L4 configurations, subject to actual SKU, region and driver availability. Record mismatches in GPU count, VRAM, CPU, memory, disk and networking. Compare on-demand instances first. Defer interruptible capacity to a separately authorized trial.

- **Screening ceiling.** One worker host at a time. For each of two providers, two engines, four primary views and two profiles run one cold attempt and three warm attempts at concurrency one. Maximum 128 attempts. Cold means a fresh worker process and cleared scene cache. Measure instance boot separately. Report each cell individually.
- **Concurrency probe.** On FX04 use the primary and alternate camera as a simultaneous pair only if conservative combined memory estimates fit the approved envelope. Three warm pairs per provider, engine and profile add at most 48 attempts. Keep the same cache policy as the single-job comparison. A rejected pair is capacity evidence. Never force exhaustion.
- **Recovery probe.** Exercise the cases below locally with synthetic jobs and fake ledger entries. No extra cloud fault injection or cloud retries are included in the 176-attempt ceiling. A smaller signed budget takes precedence. Log omitted cells.
- **Tail study.** Screening provides ranges and raw values only. For a separately approved repeated workload, freeze arrival schedule, sample count and cohort before execution. Proposed reporting rule is at least 30 completed independent observations for P50 and 100 for exploratory P95 per homogeneous cohort. Sort durations and select rank ceil(p × n), one-based. Report sample size, dispersion, failed, timed-out and censored counts alongside conditional completion quantiles. Treat simultaneous jobs as clustered. Never pool cold and warm, different engines, devices, profiles or concurrency levels to reach a count. No SLO follows from sparse data.

| Injected condition | Required observation |
|---|---|
| Capacity unavailable or memory estimate above envelope | Queue or reject with reason and back-pressure, no false start |
| Cancellation while queued, preparing, rendering or verifying | Exactly one valid terminal outcome per attempt, consumption recorded, partial output inaccessible |
| Lost worker followed by delayed callback | Fence the expired lease, issue at most one linked synthetic retry, reject stale publication and duplicate settlement |
| Duplicate submit or repeated outbox event | Scoped idempotency prevents duplicate logical job and chargeable effect |
| Deterministic scene failure, missing proof or changed profile | No blind retries, quarantine unsafe output, retain original profile and diagnostic record |
| Budget alarm or telemetry loss | Stop admissions, alert the assigned operator and retain reconciliation evidence |

Record run and pair IDs, fixture and manifest hashes, hardware and driver, complexity counts, profile, builds, configuration, worker and attempt lineage. Capture queue depth, arrival rate, cache state, CPU, peak RAM and VRAM with sampling interval, GPU seconds, timestamps and clock source for submission, admission, preparation, render, verification and delivery. Report queue wait, conversion, render, verification and end-to-end separately. Measure import once where shared and disclose amortization. Report delivered stills per elapsed wall hour including idle and retry time. Keep raw timings, failures, private outputs, redacted logs, independent reports and invoice references linked to the programme run record.

## Economics, stopping and decision

For each preview and final cohort compute costs in one declared currency. Use provider billing increments and minimums. Partition shared host time once, including failed attempts, idle and retries. Allocate shared costs by declared usage weights and show unallocated amounts. Never add separate GPU prices to a bundled host rate.

- Host cost = sum of billed host hours × applicable hourly rates across instances.
- Total = host + separately billed preparation and verification + storage GB-months × rate + transfer GB × rate + requests + orchestration + logs + applicable licence charges.
- Cost per accepted still = allocated cohort total divided by unique accepted logical outputs. With zero accepted outputs report undefined and retain total spend. Distinguish estimated, metered and invoiced costs. Report overhead, retry waste, idle fraction and sensitivity to utilization and failure rate. Never convert lab consumption into customer charges.

Reject a new batch if incurred cost plus outstanding commitments, worst-case batch cost and cleanup reserve would reach the approved cap. Stop at the first authorization expiry, resource limit, missing cost visibility, rights issue, isolation failure, unexplained baseline mutation, false verification, duplicate debit or stale publication. Fence affected jobs, quarantine evidence, notify the named owner and verify teardown. Resume only after documented review.

Return paired raw results, limitations, reviewed quality evidence, capacity and cost curves, failure logs and a recommendation or an explicit inconclusive result. Apply Master A13.8 and [approval routing](../governance/approval-matrix.md). AUD-C-06, ML-A10-05, ML-A10-07 and PRD-007/008 D5 decisions require measured evidence and human review. No production selection or paid service follows from this plan.
