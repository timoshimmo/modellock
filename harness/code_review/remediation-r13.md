# R13 engineering review · 30 December 2026

From 95e4e86, [plan](../build/stage-0-r13.md) and [Prompt 10](../../docs/stage-0/remediation-r13.md). The changes investigate RND-FR-002, RND-FR-004, RND-FR-008 and VER-FR-009. This is a synthetic CPU lab. No new data access, product profile or delivery authority.

The [full film](../r13/native/README.md) checks sampling and filtering in one generated view. The [Cycles specialist](../r13/controls/README.md) checked three further regions, and the [lineage specialist](../r13/lineage/README.md) challenged R12 output substitution and replayed both engines. R13 keeps all 30 original job and scene readbacks to reduce the R12 archive gap. The worker hashes and image checks still rely on local storage and a trusted coordinator.

## Independent challenge

A separate read-only Codex review covered Prompt 10 across the eight requested disciplines. Architecture and Scene support only provisional conventions and bounded local invariants. BIM and Security still lack operator and host evidence. Geometry needs camera tolerances. Rendering and QA cannot rank the unmatched engines or accept one intersection as proof of seamless tiling. Product has six unresolved critical findings. The review recommended HOLD and checked the three Cycles hashes while the film was rendering. Integration added checks against regenerated job, seed, position and receipt data for every tile and both sets of probes. All eight join lines are also compared with the earlier monolithic frame. This engineering review conveys no human approval.

## Validation

Run `bash harness/r13/check.sh` from a clean archive with the inherited R12 settings, including ML06_DEPS, R3_NATIVE=1, MI_DEPS, EXR_DEPS, OIDN_LIB and the original R8_RAW, R10_RAW, R11_RAW, R12_RAW, R12_REGION and R12_HOLDOUT folders. For original worker replay set R13_RAW, R13_PROBES and R13_CONTROLS to the tile, Mitsuba probe and Cycles control roots. The inherited chain and new checks run in separate clean archives for this pass. Timings are excluded from regenerated image comparisons.

Two initial attempts under concurrent rendering reached readiness limits in the R2 private supervisor replay and R1 isolation test setup. Both stopped before a result. Keep the original timeouts. Run timing-sensitive checks separately from the full render. Reproducing historical local controls gives no independent isolation guarantee.

After assembly the separate reviewer decoded the EXR, checked 24 tile digests, 30 readback entries and the raw display mapping, and recomputed all 28 mean and p95 pairs and eight join comparisons. The one increased cross-engine difference is recorded in the film report. This checks arithmetic within the same trust domain. No human rating was collected.
