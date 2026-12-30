# R10 · Interrupting a private evidence commit

Prompt 10 criterion 10 stays open. RND-FR-008 / RND-QA-008 and VER-FR-009 remain under investigation. This [trial](trial.py) extends the [R6 ordering experiment](../../r6/fence/README.md) and [R7 interruption trial](../../r7/assurance/receipt.py) with commit boundaries on one host. Only a generated [R9 comparison](../../r9/detail/comparison.png) and its [report](../../r9/detail/evidence.json) are used. Exact SHA-256 pins, the report's plate reference and its blocked, approval-pending state must agree. There is no geometry approval, access grant or delivery operation.

Each case starts a fresh temporary SQLite WAL database. A separate local process writes under BEGIN IMMEDIATE with FULL synchronous mode. The supervisor waits at a pipe barrier after writes, then interrupts the worker with SIGKILL either before commit or immediately after commit returns, before normal completion. It inspects via fresh connections during the write, at the kill barrier and after process exit. Inspection also requests a write reservation, so concurrent contention blocks it. It checks both stored byte strings and operation history on each read. PRIVATE_MATCH only records a local digest match. No stored bytes leave the trial.

| Interrupted action | Recovery before commit | Recovery after commit |
|---|---|---|
| Insert diagnostic and journal row | No record | One private match |
| Record stop intent | Prior private match still possible | STOPPING blocks inspection |
| Finalize revocation | STOPPING blocks inspection | REVOKED blocks inspection |

**Ordering risk.** A stop request can be lost before its first durable commit. Arrival alone cannot count as revocation. The trusted controller rechecks history, retries the missing write and verifies final revocation. Every case ends with one retained historical record and a rejected late insert. Even a private match has delivery BLOCKED. No result is a reusable token.

Run from the repository root with Linux and Python 3.12.

```sh
set -o pipefail
python -B -m unittest discover -s harness/r10/publication -q
python -B -m harness.r10.publication.trial | cmp - harness/r10/publication/evidence.json
```

The [six crash observations](evidence.json) omit volatile process IDs. [Denial tests](test_trial.py) include missing staging, damaged rows, duplicate insertion, a competing writer, missing database and revocation before the first insert. This fixture assumes trusted local files and controller, one project and no malicious database rollback. Process loss does not emulate power loss. It does not integrate the live geometry verifier, signed identity services or independent storage. Platform, Security and QA must repeat with separately administered authorities, delayed acknowledgements, partition and recovery, real verifier loss and an explicit decision on revocation timing.

### Accepted stop request

The six cases above include the unacknowledged pre-commit loss as a negative control. In two further runs, a controller commits a receipt for this single pinned job before acknowledging the request. Snapshot checks consult the receipt within the same write reservation. An accepted stop prevents a new index and suppresses private matches even when the downstream worker dies before recording STOPPING. Recovery completes revocation and repeated recovery leaves history unchanged. A crash before acceptance still needs caller retry. Missing receipt rows block inspection. This one-job receipt has no cross-service or multi-tenant authority.
