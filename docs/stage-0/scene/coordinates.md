# E04 · Coordinate contract, trial 1

This is a provisional interpretation of PRD-004 and [ADR-006](../../architecture/adr/ADR-006.md). AUD-C-03 and ML-A10-03 require BIM, geometry and QA review and Technical Lead and Product approval. The numerical checks below grant no import eligibility, route tolerance or verified rendering claim.

## Frames and conversion

Use a right-handed Cartesian engineering frame in metres, with X cross Y equal to Z, positive Z up. The canonical origin is a recorded source anchor. A source zero anchor must be explicit. Do not fit axes to geometry, snap to a grid or infer north, gravity or a coordinate reference system. Keep site anchor, horizontal and vertical references, CRS, georeference transform, original unit declaration, axis basis, handedness and conversion evidence with the immutable source mapping. Record unknowns explicitly. Unresolved required conversion data blocks promotion.

Column points have homogeneous weight 1. Store finite affine matrices as 16 row-major numbers, translation at indices 3, 7 and 11, final row [0, 0, 0, 1]. Apply B before A in A × B. The root local transform is its world transform. Child world = parent world × child local. Convert row-vector inputs by transposing once at the boundary. Do not confuse storage layout with multiplication order.

Let s be positive metres per source unit, P a signed permutation mapping source components into canonical X, Y, Z, and o the source origin in source units. For example [1, −3, 2] selects x, −z, y. The [coordinate helpers](../../../harness/lab07/coordinates.py) expose the following mappings.

| Operation | Definition |
|---|---|
| Source point to canonical | q = s P (p − o) |
| Canonical point to source | p = o + Pᵀ q / s |
| Displacement | s P d, with no translation |
| Source-to-world matrix C | Linear part s P and translation −s P o |
| Source-to-local basis B | Linear part s P and zero translation |
| Local mesh coordinates | B × v |
| Converted root | C × root × B⁻¹ |
| Converted descendant | B × local × B⁻¹ |

For large site coordinates subtract o before scaling via `to_canonical`. Recover with `to_source`. A flattened C is useful for interoperability but its translation may lose low bits through cancellation. Do not reapply source conversion to adapter output already in canonical space. In particular, record what an IFC geometry API returns independently from declared project units, and distinguish FBX wire axes from the evaluated importer frame. Normalize camera positions and clip distances consistently. Keep optical parameters in declared units and preserve projection and lock metadata.

Keep shared mesh data local and every occurrence transform distinct. Retain signed scale, shear and reflection, including negative determinants. When converting a reflected mesh basis, reverse triangle winding once together with matching corner attributes. Account separately for per-instance world parity when projecting front faces. Never rewrite shared baseline faces for a mirrored occurrence. Transform normals by normalized inverse transpose of the linear block. These are projection obligations, outside the point helpers. Record any unsupported parity, geodetic conversion or camera semantics as a loss.

## Precision and replay

Keep binary64 from canonical ingestion through storage and computation. Preserve source bytes and precision history. Binary64 cannot restore discarded source bits. Use finite round-tripping JSON numbers, no decimal truncation or UI rounding. Display buffers may be rebased separately and must never feed back into canonical data. The inverse uses exact rational elimination on the stored coefficients before binary64 output. Singular matrices fail inversion. Overflow, ill-conditioning and unresolved source precision require review. Invertibility alone does not establish numerical adequacy.

Run from the repository root.

```sh
python -B -m unittest -v harness.lab07.test_coordinates
(cd harness/lab07 && python -B -c 'from test_coordinates import residuals; print(residuals())')
```

The tests use independent analytical landmarks. Absolute error is the Euclidean distance to the expected point. Relative error divides by its norm for these nonzero references. For a zero reference report absolute error only. Replay compares the reimported recovered source against the original analytical canonical landmark.

| Synthetic control | Source absolute / relative | Canonical metres absolute / relative | Replay metres absolute / relative |
|---|---|---|---|
| Millimetres, Y-up centimetres and mirrored metres, same landmark | 0 / 0 each | 0 / 0 each | 0 / 0 each |
| Site offset (6000000000, −4100000000, 1000) mm | 0 / 0 | 0 / 0 | 0 / 0 |
| International foot | 1.2561e−15 ft / 1.3787e−16 | 1.1102e−16 / 3.9981e−17 | 2.4825e−16 / 8.9401e−17 |

All five JSON reloads preserved the calculated coordinates exactly. A 3–4–5 metre triangle, nested quarter turns, shared vertex with a reflected instance, shear and invalid input controls also ran. Test bounds cover these specific analytical values only. The synthetic encodings do not prove equivalent application exports. Winding, normal transport, arbitrary CRS conversion and independent application-route fidelity still require separate evidence.
