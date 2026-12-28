# E06 · Geometry comparator challenge

**Keep an exact integrity check and a separate semantic comparison.** On these synthetic controls, hashing detected all eight deliberate changes per input but flagged an equivalent renumbering. Spatial matching recognised the renumbering. Both numerical approaches missed the two smallest deliberate edits under the trial radius. No method alone warrants release.

## Scope and labels

Run `python harness/lab08/alternatives.py` from the checkout root. The [standalone benchmark](../../../harness/lab08/alternatives.py) uses only the Python standard library and two generated Lab 07 snapshots. It emits JSON with input, script and mutation digests, schema, adapter, baseline, classifications and measurements. No files are modified. The case set is deterministic and implementer-labelled, with no held-out validation or application-route credit.

The challenge measures a subset of geometry under the existing metre, Z-up contract. Compare non-camera occurrence IDs, source IDs, names, kinds, parent and mesh references, visibility values, material slot assignments, and local and world matrices exactly. Compare each unique mesh once. Preserve polygon order and winding. Fixed keys let us isolate geometry changes without testing the baseline seal. Unchanged unknown visibility is compared as a recorded value and cannot establish actual visibility.

The colour-only control changes a material record outside that subset. It exercises exclusion, not authorisation. A translation corrupts one stored world transform. The identity controls remove an occurrence or add an occurrence with distinct keys. The connectivity edit replaces one face index without altering face or vertex counts. The winding edit reverses one polygon. The equivalent permutation reverses vertex order and remaps every face index. Separate cases duplicate an occurrence ID and remove referenced mesh evidence. These last two must be withheld.

## Method and complexity

- **Digest.** Hash both complete keyed projections using SHA-256 and compact sorted JSON. Cost grows with encoded bytes plus key sorting, with linear temporary storage. Object list order is neutralised. Vertex numbering and lexical number forms can affect the digest.
- **Indexed.** Compare cardinality, corresponding local coordinates by Euclidean distance and ordered face index lists. Expected linear time in occurrences, vertices and face corners, with key tables proportional to occurrence and mesh count. Fast when indices remain stable.
- **Spatial.** For each mesh build a uniform grid of source points with cell width equal to the trial radius. Search the query cell and its 26 neighbours. Require one candidate per vertex and no reuse before remapping face indices. Ambiguity blocks the comparison. No fitted translation or rotation. Expected linear indexing and storage, with query cost proportional to vertices plus examined candidates. Coincident points can force quadratic enumeration.

The numeric probe radius of 2⁻²⁰ m is an artificial binary step for exercising comparison boundaries. Displace one vertex along local Z by half, exactly and twice that radius. Label every deliberate displacement prohibited independently of the comparator. Both numeric comparators accept equality. Local distances can scale differently in world space across instances. This probe must never supply a production tolerance.

## Results by input

Each row executed all 13 planned cases. Positive means prohibited. The two withheld cases per row yielded no unknown decisions and are outside the binary denominators. FPR uses three equivalent controls and FNR uses eight prohibited changes.

| Input | Method | TP | TN | FP | FN | Withheld | FPR | FNR |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| IFC4 | Digest | 8 | 2 | 1 | 0 | 2 | 1/3 | 0/8 |
| IFC4 | Indexed | 6 | 2 | 1 | 2 | 2 | 1/3 | 2/8 |
| IFC4 | Spatial | 6 | 3 | 0 | 2 | 2 | 0/3 | 2/8 |
| FBX7400 | Digest | 8 | 2 | 1 | 0 | 2 | 1/3 | 0/8 |
| FBX7400 | Indexed | 6 | 2 | 1 | 2 | 2 | 1/3 | 2/8 |
| FBX7400 | Spatial | 6 | 3 | 0 | 2 | 2 | 0/3 | 2/8 |

For each case measure the median of 21 calls with a monotonic clock. Measure peak Python allocations separately with tracemalloc on one additional call. Exclude fixture creation, loading, field extraction and process startup. The summary reports the median of case medians and largest allocation peak. Timing includes early exits. On a local exploratory run, indexed comparison took roughly 7–9 µs, spatial 47–48 µs and digest 103–189 µs across the two inputs. Python peaks ranged from 1.7 to 12.5 kB. Shared-host timings vary. These eight-vertex meshes cannot establish capacity.

Separate index build and full query timings include dense probes of 16, 64 and 256 coincident points. All queries were ambiguous, producing 256, 4,096 and 65,536 candidates respectively. The decision procedure withheld all three. Real workloads need candidate and work budgets with explicit inconclusive outcomes.

## Decision limits

Use exact guards for identity and sealed evidence, then inspect geometry deltas. Use spatial correspondence only to investigate disputed indexing with independent evidence. Do not waive changed coordinates merely because a plausible pairing exists. This benchmark omits camera optics, evaluated geometry, UVs, lighting and approval or rollback logic. Missing mappings, untested routes and open numeric profiles remain subject to AUD-C-01 and ML-A10-01. Independent geometry, QA and product review remain required.
