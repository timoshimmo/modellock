# R13 · FX04A output lineage

[R12 full frames](../../r12/full/README.md) and both [region trials](../../r12/region/README.md) can be checked together without rendering again. [The receipt](evidence.json) indexes the source job, per-engine capture summaries, full and region jobs, images and metrics. This diagnostic contributes to RND-FR-008 / RND-QA-008 and VER-FR-009 / VER-QA-009. Delivery remains blocked and approval pending.

## Reproduce

Use the R12 lab environment with OpenEXR 3.3.7 on the Python path and `OIDN_LIB` pointing to the pinned CPU library. From the repository root run

```bash
set -o pipefail
python -B -m unittest harness.r13.lineage.test_lineage
python -B -m harness.r13.lineage.report | cmp - harness/r13/lineage/evidence.json
```

The replay checks the local R12 manifest and follows its R11 and R10 links before decoding the selected archives. It rebuilds FX04A, allows only the specified raster, sample count, seeds and region changes, checks usage against each job and engine, and compares the retained seed 812 region capture summary to the R10 view. It reads each scene-linear EXR, verifies its job, engine, colour metadata and pixels, reruns CPU OIDN and display mapping, then compares every display pixel, all three plates and the stored comparison metrics including the 813 holdout. Any discrepancy or missing dependency stops the replay. A CPU or library difference can require investigation even if the image looks unchanged.

## Limits

Fixed synthetic archives and a trusted, stable checkout only. The manifest pin detects accidental replacement relative to this code. It cannot authenticate its author or establish independent custody. R12 retained neither the original full-frame worker capture nor a separate 813 capture in Git. Their camera relationship follows from reconstructed job settings and archived records. Replaying the filter does not prove how the EXRs were rendered. Independent scene and camera verification, signed output provenance, external reviews and delivery approval remain open.
