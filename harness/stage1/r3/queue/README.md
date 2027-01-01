# R3 • Local queue fault rehearsal

Prompt 14 row 13 covers RND-FR-007 / RND-QA-007 and RND-FR-012 / RND-QA-012. Additional checks exercise capacity (RND-FR-006), usage (RND-FR-009) and deduplication (RND-FR-013). Run on Linux from the repository root with Python 3.12.

```sh
python -B -m unittest -v harness.stage1.r3.queue.test_lease
python -B -m harness.stage1.r3.queue.rehearse | diff -u harness/stage1/r3/queue/metrics.json -
```

[Lease logic](lease.py) reconstructs the first Preview job from the pinned [R3 admission](../run/history.json) using the prototype pipeline. Each SQLite transaction takes the write lock before checking the original job, event history, usage, worker, generation and deadline as applicable. A test coordinator advances a shared virtual clock. Attempt numbers fence old workers. Retry requires an explicit action and retains the two-attempt limit.

[Two spawned processes](rehearse.py) race after a capacity refusal leaves the job queued. The coordinator kills the winner during VERIFYING, advances to expiry, retries and replays delayed messages. A successful second worker exits after commit and before acknowledgement. A fresh queue instance reopens the file and repeats submission and completion. [Measured results](metrics.json) show one initial claim, three stale denials, one completion and one simulated usage row. [Tests](test_lease.py) also inject a failed ledger write, altered records, cancellation, attempted early completion, heartbeat renewal and exhausted retries.

Only synthetic message markers are committed. COMPLETE describes the test state machine. The rehearsal produces no verification verdict, image, charge or delivery and uses no GPU. The two processes trust the same host, clock controller and SQLite file. Worker names are labels without authentication. Separate hosts, provider outage, independent metering and secure worker identity still require an approved trial. Lease policy and billing rules remain open.
