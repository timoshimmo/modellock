# E04 · Storage and query comparison

**Recommendation for review, 28 December 2026.** Keep the internal snapshot authoritative in this prototype. Use a derived OpenUSD projection only for consumers that accept its declared losses. All 24 IFC vertex occurrences moved after projection. The largest displacement was 2.6656007796404325 × 10⁻⁸ m. No approved tolerance establishes whether that is acceptable. The FBX projection preserved its 48 observed positions exactly. Neither test establishes import fidelity against the original authoring model.

## Measurements

Two separate synthetic FX02 controls, each compared with itself across representations. The hybrid loads both the internal authority and the same derived USDC file. See [raw timings, digests and counts](comparison.json).

| Input | Representation | Bytes | Median load and query (ms) | Peak RSS (KiB) | Moved vertices |
|---|---|---:|---:|---:|---|
| FBX | Internal | 9000 | 0.150 | 13040 | 0/48 |
| FBX | OpenUSD | 4970 | 3.411 | 107932 | 0/48 |
| FBX | Hybrid | 13970 | 5.525 | 107500 | 0/48 in both |
| IFC | Internal | 4901 | 0.080 | 13008 | 0/24 |
| IFC | OpenUSD | 3599 | 2.911 | 106672 | 24/24 |
| IFC | Hybrid | 8500 | 4.211 | 107188 | 0/24 authoritative, 24/24 projected |

Each mode and input used a separate Linux process with seven consecutive reads. Timing covers opening, decoding and extracting occurrence and mesh records. It excludes interpreter and package imports, export, schema validation and subsequent comparisons. First-use latency is in the raw series. Peak memory is the process high-water mark from Linux VmHWM, including the loaded runtime. Disk sizes exclude dependencies and use compact JSON. These tiny inputs on a shared host cannot predict large-scene performance. Smaller USDC files also omit data.

## Query fidelity and limitations

- The internal reader retained the complete normalised snapshot digest. In both formats every queried ID, source ID, name, kind, parent reference, mesh reference, visibility value, material ID list, face assignment, world transform and face index sequence matched. The FBX control has ten occurrences and IFC has six. A mismatch in those attributes stops the comparison.
- The projection uses one flat Xform per occurrence, transposed double matrices, metres and Z up. Mesh points are standard single-precision USD points. Compare corresponding vertices by index after applying each world matrix, with no fitting or rounding. The IFC projection had RMS displacement of approximately 2.06924 × 10⁻⁸ m. This is a representation comparison, independent of verification thresholds.
- Parentage, shared mesh IDs, slot assignments and unknown visibility rely on custom metadata. A generic viewer can display an unknown visibility as inherited. Geometry is repeated per occurrence. The projection has no native hierarchy, authored instancing, local transform stack, UVs, shader networks, texture links, camera optics, light parameters, environment, variants, import warnings or baseline history. Camera and light nodes carry identity and pose only. These are limitations of this adapter. Broader OpenUSD authoring remains untested.
- Changing the internal schema requires reviewed reader migrations. Using USD alone would require a constrained schema for the missing semantics, migration of custom data, versioned reader checks and a precision strategy. Hybrid exchange adds another mapping and cache to invalidate. Rebuild from the exact source digest when the contract or adapter changes. Never recover the authoritative baseline from the projection.

## Replay and rights

Use the [comparison script](../../../harness/lab07/compare.py) with the lab model dependencies and the two fixed local snapshots. The script generates a temporary self-contained USDC layer without external asset references. No third-party layers or customer files are in scope.

```sh
PYTHONPATH=/tmp/usd07 OPENBLAS_NUM_THREADS=1 python harness/lab07/compare.py
```

The isolated dependency directory used the CPython 3.12 Linux x86-64 manylinux 2.27/2.28 wheel for `usd-core==26.11`, SHA-256 `c412fa1d2a5dd0c7bc65484ffe34add8f3fc7b03510867e7e019bcaf06b76177`. The runner limits USD worker threads to four. Wheel metadata identifies LicenseRef-TOST-1.0. The packaged Tomorrow Open Source Technology License grants use and distribution subject to conditions including licence and notice preservation and change notices. Section 6 restricts trademark use. Review bundled dependency notices and actual distribution terms before shipping. No wheel is redistributed here.

[ADR-006](../../architecture/adr/ADR-006.md) remains proposed. AUD-C-03 and ML-A10-03 still require independent review, wider fixtures, migration evidence and approval by Technical Lead and Product.
