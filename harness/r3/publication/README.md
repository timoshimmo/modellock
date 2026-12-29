# E09 row 10 · R3 private publication replay

**Local process boundary demonstrated. All external delivery remains BLOCKED.** This trial tests the interval between a diagnostic receipt and writing a synthetic object to a private store. It does not grant a real approval or expose a URL. See RND-FR-008/012/013, GEO-FR-010/011, VER-FR-009/010, AI-FR-006/013 and the [R2 authority trial](../../r2/authority/README.md).

## Mechanism

The [controller](replay_publication.py) replays the R1 packet and initializes one R2 authority per temporary private database. A separate staging process checks the candidate against the pinned request, artifact and response. The controller uses R2 to consume a matching reply. Distinct [publisher and reader processes](private_store.py) receive only a local database path, action, logical time and scoped handle. A pipe barrier lets the controller change authority after a publisher receives its handle but before the publisher begins its transaction.

Each publication or read rechecks the namespace, current authority, revision, fence, monotonic trial clock, lease, original ticket, payload digest and exact receipt inside a serialized SQLite write transaction. Publication copies actual bytes into a private object table and records the matching journal entry in the same commit. A read recomputes the object digest and returns only a status. Each revision can have at most one object. Historical bytes remain inaccessible to the gated reader after revocation. Scratch storage is removed at scenario exit. The controller reconciles receipt, journal and object keys separately.

## Results

The [12 scenario records](evidence.json) use private R1 Cycles FX02 EXRs. The retained test replay stages the corresponding JSON captures and checks that decisions agree. The plain and finish cases are historical controls. There is no real user authority.

| Cases | Observed result |
|---|---|
| plain | One private insertion, duplicate ignored, gated read successful |
| revoked, rollback, restart | Each intervention after a receipt and before insert prevented publication and gated read |
| revoke-after | Private read worked before revocation. Subsequent reads and new publication attempts were denied despite one historical object |
| expired | Publication at the expiry tick failed and clock regression was rejected |
| superseded | The waiting publisher, stale reply and old read handle were fenced. Only the replacement inserted an object |
| missing, lens, drift | No publication without a receipt, after camera mismatch or after staged bytes changed |
| before-commit | Exit 73 after the object insert but before journal and commit left zero objects and journal entries. Restart fenced the late callback |
| after-commit | Exit 74 before acknowledgement left one object and journal entry. Two retries returned duplicate |

Seven tests also replayed one handle against a different namespace, challenged post-publication corruption and raced four publisher processes. The race produced one insertion and three duplicate responses. The first development run stalled because the paused worker awaited end of input. The worker now reads one command line and the controller bounds the handshake.

## Reproduce

Run from the repository root. The tests need the checked-in R1 packet and the Lab 08 Python environment. The private command needs the original local R1 campaign with its matching hashes. A new export can change the FBX digest and must be reviewed separately.

```sh
export OPENBLAS_NUM_THREADS=1
python -B -m unittest discover -s harness/r3/publication -v
python -B harness/r3/publication/replay_publication.py
python -B harness/r3/publication/replay_publication.py /tmp/r1render3 | cmp - harness/r3/publication/evidence.json
```

**Residual risk.** These processes share a trusted host identity and one SQLite database. The namespace prevents accidental cross-trial replay but grants no authentication. An earlier authorized read cannot be recalled. Logical time and synchronous local transactions do not establish distributed revocation, independent verifier trust, remote storage consistency, power-loss durability or an approved live policy. R2 prevents replacing a receipted attempt in the same revision, so supersession precedes receipt and restart tests the stale-receipt boundary separately. Platform, Security and QA still need to challenge distinct authenticated services and separate storage under delayed messages, partition and key revocation before authorizing customer delivery.
