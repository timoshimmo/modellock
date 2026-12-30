# R5 · Criterion 09 · Local conversion provenance

**Delivery BLOCKED. Qualification remains FAIL.** GEO-FR-004/005/010/011/012, GEO-QA-004/102/103, AUD-C-01. This supplements the [R3 comparator](../../r3/geometry/README.md) and changes no baseline, tolerance, approval or eligibility.

## Scope

The [trial](trial.py) pins [FX02 authored geometry](../../r4/FX02/source.json) and [actual FBX observations](../../r4/FX02/fbx.json). A direct exact comparison still reports geometry CHANGED and camera BLOCKED because of lost active selection. No historical producer signature exists. Never apply these new receipts retroactively.

Starting from the two authored indexed meshes and two authored perspective views, three new synthetic designs held out of R2 and R3 translate objects and cameras together by integer millimetres and specify new clip distances. The second challenges a large horizontal offset. The R5-length-v1 diagnostic covers right-handed Z-up world positions, ordered mesh names, vertex and face lists with winding, active view, camera IDs, world matrices, projection, sensor, lens and clipping. It excludes shading, object hierarchy, underlying IFC entities and unsupported camera fields. It is a narrow derivative of the recorded observations, outside the canonical schema. Full scene checks must still run.

A fresh local [producer](producer.py) creates an ephemeral Ed25519 key per conversion. The parent obtains the public key from the child pipe before sending a challenge. The child computes binary64 metres via division, multiplication or centimetres and signs its observed source and conversion digests bound to the controller's nonce, requested method, protocol, fixture pins and producer digest. A separate implementation uses exact rational operations with explicit binary64 rounding after each operation. The controller verifies the signature against the expected child key, expected challenge, source and independently recomputed output. Only the authenticated shadow is used to diagnose downstream probes. Missing authentication blocks both dimensions. There is no tolerance or search for the nearest conversion.

## Results

[Evidence](evidence.json) records the stable source and output digests, direct division comparison and diagnostics. The nine conversions would show six geometry and four camera differences against direct division alone. With the recorded arithmetic, each conversion receives eight probes. A clean snapshot, one representable vertex step, a winding reversal, camera translation, one representable near-plane step, active selection switch, missing face and missing active binding yield 72 snapshots. The scorer joins labels after comparison.

| Dimension | Detected edits | Unchanged | False positives | False negatives | Withheld |
|---|---:|---:|---:|---:|---:|
| Geometry | 18 | 45 | 0 | 0 | 9 |
| Camera | 27 | 36 | 0 | 0 | 9 |

The 43 mm ambiguity persists. A one-step edit after division can exactly match unedited multiplication. Unknown history cannot be inferred from the final value. Incomplete evidence remains blocked. SAME describes only the exact measured dimension, with no assertion about invisible operations or unmeasured fields.

## Repeat and challenge

From repository root with Python 3.12.14 and cryptography 50.0.0 run

```sh
python -B -m unittest discover -s harness/r5/geometry -q
python -B -m harness.r5.geometry.trial | cmp - harness/r5/geometry/evidence.json
```

Six methods cover replay, stale challenges, wrong keys, source changes, tampering, a validly signed wrong conversion, malformed evidence and numerical ambiguity. Signatures, random nonces and ephemeral keys are exercised live and excluded from the deterministic summary. The summary is not independently verifiable custody. Producer and controller share the host, OS identity and Python runtime. The parent selects inputs, code and context. The key authenticates the child for the live exchange only. There is no durable replay ledger. Candidate mutation labels and the scoring code are local, correlated and unblinded. No classification of historical FBX loss as benign follows.

For external qualification, independent QA must retain blinded source and post-import mutation labels, instrument a real exporter and reader under separately managed identities, verify signed receipts against a trusted build and unique run registry, and countersign complete scene, operation and output histories. Challenge omitted evidence, mixed conversions, silent edits and retries. Geometry, Security and Product must review error budgets and approve the route-specific semantics first.
