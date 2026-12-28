# R1 · Imported FX02 render and verification trial

**All six deliveries BLOCKED.** Two CPU engines now consume the same imported fixture lineage. The [observations](observations.json.gz) contain the synthetic canonical baseline, protected manifest and six worker captures. [Requests and results](results.json) bind source, companion, baseline, manifest, simulated approval, mode, attempt, evaluated capture and EXR digests. Private raw files are excluded. Use only local generated inputs.

![Blender above Mitsuba. Original left, tint right](pair.png)

The four previews use 320 × 180, 8 samples, seed 101 and a common linear clamp and sRGB display curve. Top row Cycles 4.3.2, bottom row Mitsuba 3.7.1. The tint affects the right foreground block. Dark shading and grain limit judgement. Engine material defaults and light response differ. No quality or colour calibration claim follows.

## What the trials establish

- The controller checks the archived hashes and replays Lab 08 revision 1, a scoped UnitA slot-zero tint. Revision 2 already restored the baseline. This is a historical experiment with a test approval, never current user authority. Selecting the named imported View explicitly compensates for the missing active camera. Framing remains unknown.
- Cycles reopens the FBX with the local texture. Before and after rendering, compare dependency-graph observations for stability. Separately check identities, parents, world matrices, local vertices, face order, slot indices, UVs, lens, clip and base-colour factors against the snapshot and fixture expectations. A 1 mm local translation and a 1 mm focal length change failed their respective checks. The dependency graph cannot attest the engine's private ray input.
- Mitsuba consumes the canonical snapshot in metres. Capture the loaded split meshes and perspective sensor. Independently expand the FX02 quads by face slot and compare float32 world positions, winding, triangle indices and UVs after flipping V. Compare the camera after converting right/up/back to left/up/forward. Use exact stored values except a provisional 1e-5 degree horizontal FOV allowance for float conversion. Both mesh projections matched. Hierarchy, complete shader equivalence and texture sampling remain unproved. Material RGB values are missing from the canonical record, so this trial supplies fixture defaults. Mitsuba base-colour verification stays NOT_RUN.
- A fresh process checks the staged file digests and evaluates each comparison. Only matching Cycles controls can obtain a local diagnostic receipt. SQLite conditionally consumes each waiting attempt once. On interruption the controller cancels the attempt, kills the verifier after computation but before reply, reopens the database and submits a simulated late matching response. No receipt was recorded. Tests cover conflicting responses, duplicate and altered or missing files. A scoped local database cannot test transactional publication across services, independent attestation, live revocation, lease expiry or a crash before cancellation persists.

## Fresh run

Use the pinned environments from [Lab 08](../../code_review/prompt-08.md) and [Lab 09](../../code_review/prompt-09.md). Run from the repository root. The new FBX export may change source hashes. Compare outcomes by source identity. Each invocation uses a new directory.

```sh
set -eu
umask 077
base=$(mktemp -d)
export ML06_DEPS=/tmp/ml07deps
python -B harness/lab08/capture.py "$base/private"
python -B harness/lab08/campaign.py "$base/private" "$base/evidence"
python -B harness/lab08/evaluate.py "$base/private" > "$base/evidence/evaluated.json"
python -B harness/lab08/check.py "$base/evidence"
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B harness/remediation/bridge/campaign.py "$base/private/archive-fbx-evidence" "$base/evidence/lineage.json" "$base/trial"
python -B -m unittest discover -s harness/remediation/bridge
```

The recorded run used /tmp/r1source, /tmp/r1evidence, archive-fbx-r1evidence and /tmp/r1render3. An early worker script shadowed the Mitsuba package and failed to import. Renaming it to mi_worker.py resolved that problem. The final replay includes the persistent cancellation check.
