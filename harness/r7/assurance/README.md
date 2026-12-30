# R7 · Diagnostic geometry and verification

The [comparison](compare.py) uses [R6 design landmarks](../../r6/oracle/evidence.json) in millimetres, converted to metres. For each named box it classifies corners by axis relative to the design midplanes. It checks all eight corners, twelve triangles, complete vertex use, two complementary triangles per side sharing a diagonal, and outward orientation. Duplicate positions for split attributes must agree. Missing or ambiguous structure blocks evaluation. A reversed face or any nonzero distance to the nearest designated corner is CHANGED. EXACT_SUBSET is a local equality observation only. No approved tolerance, general mesh guarantee, identity recovery, self-intersection or topology proof.

All twelve solids differ from ideal design coordinates in every observation. Maximum corner distances are 6.18 × 10⁻⁷ m in Blender before FBX, 1.19 × 10⁻⁶ m in FBX readback and 2.19 × 10⁻⁷ m in IFC readback. These figures compare directly to design intent. The [FBX report](../fbx/README.md) also measures the smaller change between saved source and reimport. Negative determinant handling is explicit there. The [IFC report](../ifc/README.md) separately compares against the predicted binary32 mesh. These diagnostics never relabel measured deviations as acceptable.

## Bind and repeat

[Binding](bind.py) reads the IFC FX02 observations and substitutes the actual imported positions in the split UV layout. It checks each object independently. The chart is part of the rear wall. Each oriented triangle including multiplicity must match, allowing cyclic index rotation only. There is no interpolation or epsilon. A changed diagonal is admissible for the box shape check but would break this stricter render binding. The camera, light, textures and material layout are taken from the authored design under a separate temporary job. They are absent or incomplete in IFC. The FBX selection stays unresolved. Neither original is mutated.

```sh
set -euo pipefail
python -B harness/r7/assurance/compare.py | cmp - harness/r7/assurance/evidence.json
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B -m harness.r7.assurance.bind "$(mktemp -d)/pair"
python -B harness/r7/assurance/receipt.py | cmp - harness/r7/assurance/receipt.json
```

The extra paired render must match both the [reference plate](../render/pair.png) and the engine captures including linear frame digests. This is a repeatability test. It cannot establish calibrated photometry, human preference or camera authority.

## Interrupted verification

The [trial](receipt.py) stages the actual plate privately and issues a unique nonce to a fresh local Python process. That process recomputes the report, checks staged bytes and signs the nonce and report and plate digests with an ephemeral Ed25519 identity. The controller checks the signature once, rereads the staged plate and checks the deadline and worker state. Test cases hold a signed response past a shortened deadline or kill and reap the worker after signing before accepting the reply. Another test withholds the nonce to exercise stalled reads. Also challenge lost, cross-attempt, altered, replayed and substituted data. No receipt permits delivery.

The parent trusts the local interpreter and obtains the temporary public key directly from its child. These processes share code, storage and OS identity. The parent checks liveness at one instant, with no atomic remote commit, durable key, revocation or independent custody. The [R6 issuer experiment](../../r6/fence/README.md) is separate. Require independent service administration and live interruption tests before relying on these results.
