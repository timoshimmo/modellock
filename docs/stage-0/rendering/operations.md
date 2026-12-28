# E08 · Queue recovery and illustrative unit costs

**Local simulation only.** GPU measurement, provider pricing, billing and production verification remain untested. No external service, paid resource or customer data was used. The [machine-readable evidence](operations.json) contains 12 deterministic traces and 22 hypothetical scenarios. Monetary decimals are strings. No accepted output means a null unit cost.

From the repository root, run the checks below. The first command exercises eight tests. The second compares regenerated evidence against the recorded file.

```sh
python -B -m unittest harness.lab09.test_operations
python -B harness/lab09/operations.py | cmp - docs/stage-0/rendering/operations.json
```

## What the traces establish

[operations.py](../../../harness/lab09/operations.py) simulates a single scoped pool with eight abstract memory units, one implicit tenant and integer attempt fences. Each job key binds profile and requested memory. Events run sequentially. The only time values are injected consumption counters. Proof is a test Boolean supplied by the harness. No image is published.

| Trace | Observed invariant | PRD anchors |
|---|---|---|
| back_pressure | Two five-unit jobs cannot enter simultaneously. The second remains queued until capacity returns. The admission test separately rejects nine units. | RND-FR-006, RND-FR-014, RND-QA-102 |
| cancel_QUEUED, cancel_PREPARING, cancel_RENDERING, cancel_VERIFYING | One terminal cancellation, zero outputs and one reservation release each. A late commit is ignored. Simulated active GPU seconds are 0, 0, 3 and 8 respectively. | RND-FR-007, RND-FR-012, RND-QA-103, BILL-QA-104 |
| retry, retry_exhausted | Lost attempt 1 links to attempt 2. Its delayed callback cannot publish. Replayed submit and commit produce one logical reservation and at most one settlement. Successful retry accounts for 3 + 8 simulated seconds. A second loss terminates the job. | RND-FR-013, RND-QA-104, BILL-FR-009, BILL-QA-103 |
| scene failure, missing proof, profile mismatch | One attempt fails without retry or output. Original profile and reason remain recorded. | RND-FR-008, RND-FR-011, RND-QA-105 |
| budget, telemetry | An alert stops admissions and fences completion on the next simulated worker event. The cap test includes incurred cost, commitments, worst-case batch and cleanup at equality. | BILL-FR-004, ADM-FR-009, ADM-QA-104 |

These are partial controls against the [benchmark plan](../benchmark.md). The fake ledger uses reserve, release and settle markers only. No money, payment provider, actual allowance policy or charge decision is involved. An immutable attempt history in production still needs transactional enforcement. Simulate neither a production signature nor an independent verifier from these markers.

## Cost assumptions

Each row models a **separate hypothetical monthly cohort** of 100 unique submitted stills. One dedicated bundled host runs serialized attempts for a single session. Failures needing retry consume a full attempt, with at most one retry per job. A separate terminal rejection count reduces accepted outputs. Rejected jobs still consume compute. For example, 10 retries and 10 rejections can represent 10 initial failures followed by 10 failed retries. This is a sensitivity model without a probability distribution.

| Invented input per attempt or accepted output | Quick Preview | Final candidate |
|---|---:|---:|
| Active bundled host seconds per attempt | 12 | 180 |
| Separate preparation CPU seconds per attempt | 2 | 5 |
| Separate verification CPU seconds per attempt | 1 | 4 |
| GB kept for one month per accepted output | 0.010 | 0.100 |
| GB delivered per accepted output | 0.005 | 0.050 |

All rates below are illustrative USD assumptions. They are independent of renderer measurements and provider tariffs. Replace every input with dated, approved observations before budgeting.

- Active seconds = (jobs + retries) × active seconds per attempt. Billed seconds = active seconds divided by utilization, rounded up to a whole second, with a 60-second session minimum. Idle includes cold start, empty queue and billing increments.
- Bundled compute costs $2 per billed hour, allocated between first attempts, retries and idle. Licensing adds $0.10 per billed hour as a placeholder. No extra GPU rate is added. Actual licensing obligations remain open.
- Preparation and verification each cost $0.12 per separate CPU hour. Each attempt adds 12 requests at $0.000005 each, $0.0002 orchestration and 0.0001 GB of logs at $0.50/GB.
- Storage costs $0.025/GB-month and delivery $0.09/GB. Assume local scratch, colocated input and no separately billed intermediate transfers. No persistent idle fleet beyond the modelled session. All shared costs belong to this one cohort, leaving zero unallocated. For a mixed fleet reconcile shared time and fixed charges against invoices once.
- Sum all components and divide by unique accepted stills. A zero denominator leaves the total intact. Host retry and idle lines are already included. Throughput in the JSON is hypothetical accepted outputs per billed hour.

| Utilization | Retries | Accepted | Preview USD per accepted still | Final USD per accepted still |
|---:|---:|---:|---:|---:|
| 100% | 0 | 100 | 0.008110 | 0.112610 |
| 80% | 10 | 100 | 0.010776 | 0.152046 |
| 40% | 10 | 100 | 0.020401 | 0.296421 |
| 80% | 30 | 100 | 0.012608 | 0.178418 |
| 80% | 10 | 90 | 0.011896 | 0.168162 |
| 80% | 10 | 0 | Undefined | Undefined |

## Recommendation and limits

In these examples reduced utilization raises cost more than the tested retry increase. Measure billable idle separately before deciding whether a warm pool is justified. Keep the durable queue, transactional outbox, admission checks and lease fencing from [ADR-010](../../architecture/adr/ADR-010.md) as proposals. Challenge concurrent callbacks, lease expiry during verification, queue persistence, recovery after a database crash, atomic artifact promotion and reconciliation against provider records before reliance.

No measured GPU availability, VRAM margin, concurrent throughput, queue latency, P50/P95, cost ceiling or provider selection follows. AUD-C-06, ML-008-D5-02, ML-008-D5-05, ML-008-D5-06 and ML-010-D5-03 remain open decisions. Require preauthorized spend, region, licensing, security clearance, teardown, paired hardware trials and independent review under Master A13.8 before any provider choice. Founder, Product and Finance retain pilot and settlement decisions.
