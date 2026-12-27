# Stage 0 · Scene and verification experiments

**Proposed at 3c9086e. All cases NOT_RUN.** This is the work plan for Prompts 07–08. It grants no route support, tolerance, schema or release approval. Use the [proposed contract joins](../architecture/contracts.md), [requirement register](../requirements/requirements-traceability.csv), [QA inventory](../requirements/test-inventory.csv) and [blockers](../governance/blocker-register.csv). Master v1.3 §§6.3, 15, A2, A13.2 and A13.8 govern the proof.

**Before a run**, record the authorised source and companion hashes, rights, exact application, exporter or bridge, schema, route, export settings, adapter build, configuration, execution environment and approved isolation controls. Independently record known source facts before conversion. A synthetic canonical input can exercise the comparator while application access is pending. It cannot demonstrate import fidelity or satisfy a missing route. Keep malformed fixtures in the restricted lab. No customer files, external transmission or paid capacity under this plan.

## E04

**Canonical scene and identity.** The scene architect leads with BIM and adapter engineering. Start from screened import candidates and loss reports. Use FX01 for geometry without materials, FX02 for a furnished interior, FX03 for site coordinates, FX04 for asset and variant stress, FX05 for unsupported data and FX06 for an independently measurable reference. Follow [ADR-005](../architecture/adr/ADR-005.md) and [ADR-006](../architecture/adr/ADR-006.md).

1. On identical inputs compare a typed internal graph, a constrained OpenUSD representation and an internal snapshot with a derived exchange projection. Record versions, conversion losses, query fidelity, load time, peak memory, disk footprint, migration effort and licence constraints. Retain independent source measurements for dimensions, positions, count, relations, visibility, material slots, cameras and lights.
2. Define a trial dictionary with field types, units, precision, nullability, unknown reasons and reference constraints. Include project, source package and sidecars, import run, scene, occurrence and parent, shared mesh, transform, variant, visibility, material and texture bindings, lights, environment, camera, metadata and unsupported references. Separate groups, storeys, takes and camera nodes. An absent source camera allows a separate versioned user view. Do not invent missing source facts.
3. Trial metres, right-handed Z-up, binary64 coordinates and column-vector composition with world = parent world × local. Store original unit, axis basis, handedness, origin shift, georeference, matrix convention, reflection and winding policy plus inverse mapping. Test known distances, asymmetric axes, large offsets, nested rotations, negative scales and shared instances. Compare source → canonical → source and serialise → reload against independently calculated landmarks. Record absolute and relative residuals in original and canonical units. No UI rounding, implicit default units or fitted alignment.
4. Map source references, IFC GlobalIds where present, hierarchy paths and instance identities to distinct occurrence IDs scoped to a baseline. Preserve the source-to-occurrence table through overlays. On re-import create a new baseline and explicitly classify correspondences, including splits, merges, additions, deleted or missing objects, collisions and ambiguity. Never infer identity from display name alone or silently retarget old approvals.
5. Repeat each fixed route from clean workers and compare equivalent routes separately. Preserve raw hashes. Compare stable semantic fields with a documented list of run-specific identifiers excluded from repeatability checks. A repeatable loss still counts as a loss. Exercise prior schema reads, upgrade into a separate candidate, unknown future fields, rejected incompatible versions and fallback to the untouched reader and snapshot.

**Review packet.** Produce versioned schema and dictionary, adapter and conversion contracts, mapping sidecars, migration diffs, round-trip residuals, exception lists and candidate comparison. Once the trial contract stabilises, capture a read-only inspector showing occurrence, named camera and version on phone and laptop. Confirm the viewer never writes authoritative geometry. BIM and geometry reviewers challenge the result before Technical Lead and Product approval. Unknown protected mappings block the affected proof.

**Trace.** PRD-004 SCN-FR-001, SCN-FR-002, SCN-FR-005, SCN-FR-006, SCN-FR-008, SCN-FR-009, SCN-FR-010, SCN-FR-011, SCN-FR-012. SCN-QA-101 through SCN-QA-105. AUD-C-03, ML-A10-03, ML-004-D5-01 through ML-004-D5-04.

## E05

**Immutable baseline, approval and rollback.** The scene engineer and deterministic execution owner use E04 mappings with FX02, FX04 and FX06. Independent QA inspects storage and lineage. Follow [ADR-007](../architecture/adr/ADR-007.md) and [ADR-009](../architecture/adr/ADR-009.md).

1. Seal original bytes and companions with hashes. Preserve the import run, policy version, route assessment, losses and approved eligibility disposition separately. Freeze a lab baseline only from admitted inputs. Missing critical facts or unapproved promotion policy prevent verified eligibility. Keep diagnostic FX05 outside the accepted control set.
2. Record baseline and snapshot digest, schema and signature method versions, protected-set digest, stable occurrences, source links, membership, hierarchy, topology, vertex and face counts, coordinates, bounds, dimensions, placements, transforms, material boundaries, protected fields and locked camera values. Pin the profile and explicit exclusion reasons with reviewer and version. Unreviewed exclusions cannot exempt a difference.
3. Select one occurrence sharing a material with another. Bind explicit approval to principal, project, source, baseline, expected head, plan version and digest, exact occurrence and slot, typed old/new values, asset hashes, policy, permission, expiry and revocation. Resolve independently at commit. Exercise one scoped material override, duplicate request, conflicting payload, revoked token, stale head and competing restore. Require exactly one child for the authorised replay and no writes from invalid submissions. Unselected occurrences retain original assignments.
4. Restore the prior approved state as a successor and compare resolved fields, historical links and source, baseline and manifest hashes before and after. Inject interrupted staging. No partial revision may become visible. Attempt a protected edit in Strict Render and require denial before mutation. A separately authorised Creative branch must not inherit a Strict result.

**Review packet.** Retain a manifest schema, sample immutable references, before/after digest ledger, approval and rejection log, parent chain, resolved property diffs and restore evidence. A changed baseline, silent scope expansion, missing audit link or stale approval effect stops the experiment for diagnosis. Final signatures, storage policy and production authority require separate reviews.

**Trace.** GEO-FR-001, GEO-FR-002, GEO-FR-006, GEO-FR-007, GEO-FR-013, AI-FR-006, AI-FR-013, VER-FR-001, VER-FR-005, VER-FR-010. GEO-QA-101, GEO-QA-104, GEO-QA-105, AI-QA-103, VER-QA-101, VER-QA-102. AUD-C-04, ML-005-D5-02, ML-005-D5-03.

## E06

**Independent deterministic comparison.** The geometry lead proposes comparator candidates. A separate QA reviewer owns expected labels and withheld fixtures. Start with E04/E05 controls. Repeat on exact evaluated renderer inputs once available. Until then record final-output checks as BLOCKED. Follow [ADR-008](../architecture/adr/ADR-008.md) and [ADR-010](../architecture/adr/ADR-010.md).

Compare preflight against the immutable baseline and approved revision. Then inspect the frozen evaluated representation used for the exact cloud attempt, including modifiers, dependencies and locked camera. Match input and output digests, attempt and worker build, current publication fence, verifier lease, profile and revision. Compare the evaluated state with both the expected resolved revision and the protected baseline. A renderer self-report, attractive image or AI opinion cannot substitute for inspectable scene evidence.

| Method to trial | Complexity to measure | Failure mode and control |
|---|---|---|
| Deterministic serialisation and exact digest per protected field | Linear scan in encoded bytes once ordered, plus ordering cost | Equivalent permutations can mismatch. Use for exact identity or integrity checks and localise mismatches before semantic interpretation. |
| Indexed occurrence and connectivity comparison with numeric residuals | Expected linear traversal with keyed lookup, plus sorting where needed | Depends on trustworthy mapping. Compare topology, adjacency, winding and material boundaries independently of distance. Ambiguous correspondence blocks the affected result. |
| Spatial search to propose a vertex correspondence | Measure index build, query and ambiguous candidate counts, including dense worst cases | Nearest neighbours may hide duplication or topology loss. Require one-to-one validated correspondence. Never realign moved objects to force agreement. |

Draft a versioned profile per source route, exporter and importer build, canonical schema and verifier build. Document source precision, normalisation, origin, finite-value rules, exact discrete comparisons, position and dimension residuals, angular rotation, scale, camera projection and clipping rules, unknown handling and reviewed exclusions. Measure noise on unchanged and equivalent-source calibration runs. Sweep labelled changes around candidate limits, including equality cases, before freezing the profile for blind review. No production numeric thresholds are assigned here.

## Mutation catalogue

M01–M24 are local planned case IDs. QA records an untouched reference and independently labelled child per case with exact old/new facts, affected IDs, units, author, transform direction, expected dimensions and hashes. Begin with FX06 and repeat on applicable route fixtures. Inject prohibited changes only into disposable copies to test detection independently of policy denial. Keep one variable per trial and record combined stress cases separately.

| ID | Controlled input or change | Expected observation |
|---|---|---|
| M01 | Unchanged reference, repeated import and reload | No protected drift after demonstrated correspondence |
| M02 | Approved scoped surface finish on FX02 | Only authorised appearance changes, geometry and locked camera unchanged |
| M03 | Equivalent unit conversion with matching metadata | Same physical measurements after recorded conversion |
| M04 | Equivalent basis and winding conversion | Same orientation and placement after documented inverse |
| M05 | Vertex/index permutation with proven bijection | Equivalent connectivity and properties, despite possible byte changes |
| M06 | Offset one vertex | Localise position change beyond reviewed profile |
| M07 | Change face connectivity while preserving counts | Detect topology change despite equal counts |
| M08 | Translate or rotate one hidden occurrence, separate trials | Detect protected placement even outside the frame |
| M09 | Remove an occurrence | Detect lost membership and identity |
| M10 | Duplicate a shared-mesh instance | Detect additional occurrence despite shared mesh |
| M11 | Swap identifiers or introduce duplicate IDs | Detect identity mismatch or block ambiguous comparison |
| M12 | Reparent while preserving world position | Detect changed relationship |
| M13 | Change physical scale on one axis | Identify transform and dimension drift |
| M14 | Move a protected material boundary | Detect changed face membership independently of colour |
| M15 | Enable silhouette-changing displacement | Reject Strict operation and detect evaluated geometry drift |
| M16 | Move or rotate locked camera, separate trials | Camera discrepancy alone must not imply mesh change |
| M17 | Change projection, lens, clipping or aspect separately | Identify the exact changed camera field |
| M18 | Alter declared units without coordinate conversion | Detect inconsistent import scale or block unknown units |
| M19 | Swap axes without compensating transforms | Detect basis or placement error using asymmetric landmarks |
| M20 | Lossy import drops protected source entity | Import fidelity flags loss before baseline promotion |
| M21 | Non-manifold or degenerate input, separate trials | Retain diagnostics and apply approved eligibility rules, no assumed pass |
| M22 | Missing dependency or unsupported representation on FX05 | Identify affected dimension and hold unsupported claims |
| M23 | Unavailable verifier or missing protected evidence | Preserve NOT_RUN or PENDING as applicable, no verified delivery |
| M24 | Substitute capture from another attempt or stale profile | Reject evidence join and withhold affected delivery |

## Independent review and exit

Use the [run evidence template](../../templates/test-run-evidence-template.md). Add experiment and mutation IDs, expected labels, source and derived hashes, profile, tool builds, exact environment, command or steps, repeat index, schema, exclusions, signed-off scope, deltas, timings, memory, logs and defect/retest references. Preserve all attempts. Store private fixtures and reports only in the authorised evidence location.

For each route, build, property class and dimension, count a positive as a known prohibited change. Report TP, TN, FP and FN. Compute false-positive rate as FP / (FP + TN) and false-negative rate as FN / (FN + TP). Report zero denominators as unavailable. Show blocked, inconclusive and unrun counts beside total planned and executed cases. Exclude them from binary denominators and disclose coverage. Report incorrect passes on unknown evidence independently. Do not pool routes to conceal failures.

QA freezes labels before execution, separates calibration and held-out scenes by source lineage, challenges the verifier with undisclosed mutations and independently reproduces discrepancies. Record import fidelity, geometry, camera and appearance individually using Master A13.2. A test can pass by correctly detecting a geometry failure. Never confuse the test disposition with the scene result. Missing proof precludes PASS for the affected dimension and blocks verified delivery.

**Exit recommendation.** Submit G0 route evidence and G1 scene proof only after mappings are explainable, immutable lineage and rollback demonstrated, prohibited mutations detected in the correct dimension, unchanged controls assessed and unknown cases withheld. Require agreed tolerances and error-rate criteria, independent reruns and review of residual risks. Hold unsupported routes, missed mutations or mismatched evidence for correction. G2 separately needs renderer benchmarks and linked final captures. Geometry Engineering, independent QA and Product review assurance, Technical Lead and Product review schema, Interoperability Lead and QA review eligibility. No implementer self-certifies. See [release gates](../governance/release-gates.md).

**Trace.** GEO-FR-003, GEO-FR-004, GEO-FR-005, GEO-FR-008, GEO-FR-010, GEO-FR-011, GEO-FR-012, RND-FR-008. GEO-QA-102, GEO-QA-103, GEO-QA-104, RND-QA-105 and VER-QA-101. AUD-C-01, AUD-C-02, ML-A10-01, ML-A10-02, ML-005-A5-05, ML-005-D5-05 remain unresolved.
