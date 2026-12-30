# R5 custody rehearsal · E07 · gate 10 and 14

The [seal trial](seal.py) runs the [publication campaign](../publication/README.md) and exercises a subset of the [run record](../../../docs/stage-0/run-record.md). RND-FR-008 and RND-QA-008 cover the blocked output under pending or failed verification. The paired control stores a diagnostic privately. A delayed read after a confirmed fence must be blocked. Both cases retain blocked external delivery. Neither result verifies an image.

## Record and replay

The in-memory run records one attempt with a fresh run ID, UTC start and finish, gate, actor, scope, expected assertions, implementation hashes and PRD pair. The other four payloads are R4 FX01 reopened source, observed IFC report, the [two export inventories](../../r4/runs.json) and the exact live publication summary. See [route record](../../r4/README.md) for software, settings, omissions and fixture limits. Check source and report hashes and byte counts against repeat B, then follow the signed manifest to the case outcomes. Reverse lookup starts with the case in the summary, matches the run's assertion, then resolves the manifest and inventory to the export hashes. Original private model custody remains pending.

The manifest uses fixed relative names, byte counts, SHA-256, classification and media type. A separately passed index binds run, generation, manifest digest, scope, policy and time window. Detached illustrative index and reviewer signatures cover that whole record under different ephemeral keys. Verification needs separate trusted pins, the expected index, time and an affirmative permission input. A changed payload, stale generation, duplicate path, changed actor key, denied permission or elapsed window cannot yield a match. Corrections require fresh runs. One hour of access and two hours of nominal retention are synthetic clock controls. Actual transient data and keys are discarded on exit. No enforcement of remote retention is claimed.

From the repository root use Python 3.12 with cryptography 50.0.0.

```sh
python -B -m unittest discover -s harness/r5/custody -q
python -B harness/r5/custody/seal.py | cmp - harness/r5/custody/evidence.json
```

The [summary](evidence.json) retains stable observations only. Its digests can be replayed but it carries no signature or independent attestation. Both authorities and the permission input are simulated inside the same process. No external vault, production scanner, independently issued policy, witness, immutable storage or operator approval was involved. No render, browser, visual override, GPU or billable event occurs in this protocol trial. This is a correctness test without measured performance, cost, or image quality. A complete external attempt must capture the missing machine, telemetry, revision, access and human review records, seal payloads in controlled storage and test independent key rotation, revocation, retention and supersession before any evidence promotion.
