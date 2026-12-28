# Prompt 07 · engineering review and replay

Baseline 10373bd, 28 December 2026. [Results](../../docs/stage-0/scene/README.md) and [ADR-006](../../docs/architecture/adr/ADR-006.md) are provisional. The [trial schema](../lab07/schema.json) is generated from the Pydantic model. No source PRDs or historical QA statuses changed.

| Trace | Observed outcome and remaining limits |
|---|---|
| SCN-FR-001/002/008/010, SCN-QA-102 | Repeated snapshot, identity joins, collision rejection, mapping classifications and migration tested. No cross-baseline automatic mapping. |
| SCN-FR-009, SCN-QA-101 | Signed axes, equivalent units, large offset, inverse transforms, mirrored instance and matched IFC/FBX controls measured. Production error budget remains open. |
| SCN-FR-004/005/006, SCN-QA-103 | Zero, one and two-camera inventories exercised. Viewer handles one approximate pose. Saving a user view and final renderer selection are outside this prototype. |
| SCN-FR-012, SCN-QA-104 | Unsupported class preserved as opaque with warning, missing dependency recorded and unknown variant rejected. No real vendor extension coverage. |
| SCN-FR-003/007/011, SCN-QA-105 | Chromium exercised hierarchy selection, keyboard, touch, camera pose and reset at 390×844 and 1440×900. Source bytes unchanged. No real-device or variant editing claim. |

Independent geometry review identified misleading world-space audit settings, an implicit adapter frame and name-based IFC parent and material joins. We separated audit settings from local mesh capture, added explicit normalized frame and inverse fields and captured parent GUIDs and material entity IDs. Replayed the campaign and regenerated snapshots, comparison and screenshots. An initial test assumed distinct shapes for six FBX boxes. Inspection showed equal local cube data and independent transforms. The corrected assertion checks geometry count separately from occurrence count. Architecture, BIM and QA approval remains open.

## Reproduction

Use Python 3.12.14, pydantic 2.13.4, numpy 2.3.5, jsonschema 4.26.0, playwright 1.62.0 and Debian Chromium 156.0.8078.79. Run from repository root. The first three commands require no model generation. The browser test writes screenshots.

```sh
python -B -m unittest discover -s harness/lab07 -v
python -B harness/lab07/browser.py
python -B harness/code_review/check_prompt_06.py
```

Fourteen unit tests passed, both viewport checks passed and the five prior ingestion regression checks passed. For independent reproduction use a private empty directory, the [same Debian packages and worker controls](../../docs/stage-0/ingestion/lab.md) and the pinned [USD wheel](../../docs/stage-0/scene/comparison.md). No customer inputs. Run the final snapshot generation command only in a separate working copy, since a new export generally has a new file digest.

```sh
set -eu
umask 077
base=$(mktemp -d)
export ML06_DEPS="$base/deps"
python -m pip install --target "$ML06_DEPS" --require-hashes --only-binary=:all: -r harness/lab06/requirements.txt
python -B harness/lab07/capture.py "$base/raw"
python -B harness/lab07/capture.py "$base/pair.json" --paired
python -B harness/lab07/audit.py "$base/raw"
python -B harness/lab07/pair.py "$base/raw/ifc-FX01.json" "$base/pair.json"
python -m pip install --target "$base/usd" --only-binary=:all: usd-core==26.11
PYTHONPATH="$base/usd" python -B harness/lab07/compare.py
python -B harness/lab07/adapters.py "$base/raw"
```

In the recorded run the private inputs were /tmp/capture07b and /tmp/pair07.json. Comparison used the regenerated internal snapshots. Fresh timing numbers vary. Repeat digests bind exact input bytes. A new export is a new instance. Raw intermediate files are intentionally absent from Git.
