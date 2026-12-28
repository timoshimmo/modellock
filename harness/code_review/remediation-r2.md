# R2 · QA and independent review

[Repeat gate decision](../../docs/stage-0/remediation-r2.md) against 07002d0. The engineering session covered architecture and security. Specialist AI reviews covered BIM, geometry, QA and private receipt processing. An independent AI reviewer replayed containment and calibration, challenged authority staging and reviewed the gate recommendation from a product perspective. No human approval is implied.

## Validation

From the staged repository archive with trusted Lab 06 wheels available, run the following.

```sh
ML06_DEPS=/tmp/ml07deps bash harness/r2/check.sh
/tmp/style07/bin/ruff check harness/r2
git diff --cached --check
```

[check.sh](../r2/check.sh) chains the prior source, route, fixture, regression, evidence, governance and simulation checks with R2. The 86 earlier tests include the previous worker's expected isolation failure. Seven new containment tests, four calibration tests and twelve authority tests bring the total to 109. The [trace checker](../r2/review.py) validates 14 scoped observations against the PRD pair index and all 14 repeat grades. The [R2 checksums](../r2/evidence.sha256) include the preceding digest lists. They are revision integrity checks only.

Separate live replays from the root used the original private generated inputs. The following checks compare the bounded projections and all 17 private scenarios.

```sh
set -o pipefail
ML06_DEPS=/tmp/ml07deps python -B harness/r2/supervisor.py /tmp/r1source | cmp - harness/r2/isolation.json
python -B harness/r2/authority/trial.py /tmp/r1render3 | cmp - harness/r2/authority/evidence.json
ML06_DEPS=/tmp/ml07deps python -B harness/remediation/ifc/replay.py | cmp - harness/remediation/ifc/evidence.json
python -B harness/lab08/check.py /tmp/r1evidence
python -B harness/remediation/precision/replay.py /tmp/ml08archive docs/stage-0/geometry/evidence | cmp - harness/remediation/precision/evidence.json
```

These comparisons matched. The [fresh camera commands](../remediation/camera/README.md) also passed five regenerated Lab 06 checks. Wire fields matched the prior report and the active camera still differed. The retained Lab 08 campaign validated 38 reports and two manifests. No new route credit.

In a disposable archive of 07002d0 the following exercises wrote only to private scratch and the disposable copy.

```sh
python -B harness/lab07/browser.py
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B harness/lab10/replay.py /tmp/r2old > harness/lab10/replay.json
PYTHONPATH=/tmp/exr09 python -B harness/lab10/compare.py /tmp/bench09b /tmp/r2old > /tmp/r2pixels
diff -u harness/lab10/pixels.json /tmp/r2pixels
MI_DEPS=/tmp/deps09 PYTHONPATH=/tmp/exr09 python -B harness/remediation/bridge/campaign.py /tmp/r1source/archive-fbx-r1evidence /tmp/r1evidence/lineage.json /tmp/r2bridge
cmp harness/remediation/bridge/pair.png /tmp/r2bridge/pair.png
cmp harness/remediation/bridge/observations.json.gz /tmp/r2bridge/observations.json.gz
```

Chromium passed 390 × 844 and 1440 × 900. All four historical render repeats matched RGB exactly. A byte comparison of the pixel report differed because one Cycles synchronization-time field happened to match on this run and disappeared from the differing-header list. Both imported-view comparisons matched byte for byte across six trials. No GPU was exposed.

## Challenge findings

An initial worker startup typo prevented readiness and was corrected before the controlled campaign. The board found that the first staging design trusted a supplied tuple and accepted a mismatched capture for a private receipt. The corrected trial pins the request, evidence kind, bytes and expected reply before staging. The reviewer independently repeated substitutions against capture and EXR inputs. Four denied attempts left zero history and receipts. Valid matching controls recorded one local receipt. All deliveries stayed blocked.

Novel calibration designs showed that equivalent unit conversion and deliberate changes can produce the same numeric value. Retain these results and do not widen tolerances to make a test pass. See the [calibration report](../r2/calibration/README.md). The smallest remaining tests and responsible roles are recorded in the repeat matrix.
