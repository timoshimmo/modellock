# Corpus acquisition and admission

The [catalogue](fixture-catalogue.csv) extends the [compatibility template](../../templates/compatibility-fixture-template.csv). Its 41 IDs are requests. There are **zero admitted files**. Blank fields mean uncollected, including all hashes, rights, settings, results and evidence. Never use a request as permission or substitute it for a tested instance.

## Sampling design

Interoperability requests both FX01 and FX02 for each of the [18 route cells](route-access.csv). Expand each request for every agreed source build, exporter or bridge chain, schema or binary variant and settings profile. Repeat on importer changes. Preserve unavailable cells with [dated discovery evidence](access.md). Do not silently reduce the scope to accessible seats. Match the two exports of a source model across formats where possible. Record differences introduced during authoring separately from export and import losses.

| Family | Authoring brief and independent oracle |
|---|---|
| FX01 | Geometry only. Asymmetric dimensioned shell with opening, nested instances, mirrored component, named storeys and control points. Omit cameras and materials. Compare mm/m and up-axis variants to the same physical truth. For rendering add a separately identified lab camera and neutral look. |
| FX02 | Material-complete interior. Labelled faces, UV chart, PBR swatches, embedded and linked textures, luminaire, furniture instances and known perspective view. Record camera intrinsics and pose, light units, expected channel bindings and texture digests. |
| FX03 | Exterior with survey offset, local origin, sloped site, far and off-frame casters, sun and sky. Check world and local landmarks, clipping and projected positions. |
| FX04 | Stepped complexity series with repeated meshes, variants, many lights, high-resolution assets and multiple locked views. Record counts, decoded sizes, active variant and per-view visibility. Scale only inside lab limits. |
| FX05 | Derive separate diagnostics for missing linked texture, missing referenced model, unsupported entity and ambiguous unit metadata. Predict the affected IDs, warning and eligibility before each run. |
| FX06 | Small exact reference with asymmetric vertices, parent and child transforms, protected instance and locked cameras. Separate labelled control and mutation children for [M01–M24](scene-and-verification.md#mutation-catalogue). |
| FX07 | Inert inspection controls for the [lab limits](lab.md), denied paths and bogus format declarations. No renderer access. |

LAB requests begin with synthetic generators. Bind FX03–06 to actual route instances where applicable and use their exported versions for route conclusions. LAB alone earns no application credit. Intended tests are candidate experiments, subject to admission. E07–08 use a predeclared representative subset. E09 may replay any family regardless of its initial test list. Freeze training/calibration and unseen review sets by source family lineage before tuning. Siblings must stay in the same partition.

## Restricted instance contract

1. Author creates an immutable instance ID per export or derivative. Link parent IDs, generator revision, seed, partition and independent expected facts in the oracle record. Keep the actual inventory separate from the oracle. Record declared and detected source separately. Unknowns that affect interpretation block promotion.
2. Complete [fixture.schema.json](fixture.schema.json) in the private store. Match the request ID and, for route rows, the catalogue app and format. Record exact builds, ordered tool steps, entitlement evidence and settings snapshots, including intermediate digests in each conversion settingsRef. For a synthetic input record generator, revision and actual encoding. For a LAB derivative include the parent route instance in oracleRef. Capture counts of objects, instances, triangles, textures, lights and cameras plus bounds, coordinate conventions and unsupported content. Explicit absence needs a reason.
3. For the primary file and each supplied companion record origin, immutable object ID, byte size, SHA-256, permitted processing, permission reference and expiry or review date. Include generated content, HDRIs and transitive assets. Document deliberately absent companions in losses. Use an empty array only when none are supplied. Check synthetic authorship, public terms, licensed scope or written authorization for each use including provider transfer, benchmark and retention.
4. A second reviewer verifies evidence, rights, unique IDs, byte counts and digests independently before intake authorization. Schema validation checks shape only. Reject placeholders, expired grants, unexplained omissions and mismatches. Quarantine exceptions. Bind intake signature and instance digest in the run index. On change issue a new instance and invalidate dependent conclusions.
5. Join each run back by instance, importer build, profile and run ID. Populate result columns per run in restricted copies, including observed losses, dimensions, reviewer, test date and evidence locator. Keep publication status distinct from test disposition.
