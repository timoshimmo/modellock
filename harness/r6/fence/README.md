# R6 · Local revocation ordering · E06/E07

**Criterion 10 remains open.** RND-FR-008 / RND-QA-008 and RND-FR-012 / RND-QA-012 receive limited protocol evidence. No release or intake capability. The [R5 trial](../../r5/publication/README.md) allowed the store to finish an earlier grant before a revocation fence arrived. This experiment moves the private index decision into the issuer's transaction and gives the store only a quarantine role.

The [gate](gate.py) reuses R5 signing, project scope and verifier for the exact synthetic R4 FX01/B IFC observation. Three temporary processes exchange signed statements over pipes. The store stages only a pinned report and attests to the digest check under a one-use issuer challenge. The issuer checks the verifier, store, expiry, epoch and durable revocation flag before recording or inspecting a private index. It serializes final decisions and revocation with SQLite BEGIN IMMEDIATE. An inspection returns a status only. A missing policy file prevents issuer startup. Process restart rotates identities and requires a separate recovery decision. There is no automatic reauthorization.

The [campaign](trial.py) runs with Python 3.12 and cryptography 50.0.0. From the repository root run

```sh
python -B -m unittest discover -s harness/r6/fence -q
python -B harness/r6/fence/trial.py | cmp - harness/r6/fence/evidence.json
```

[Thirty observations](evidence.json) include both successful private operations, missing and late responses, withheld stop notifications, forced process loss and restart. Store attestations created before and after the issuer committed revocation were denied at finalization while the store was still unaware. The private index remained empty for the delayed insert. The pre-existing index remained in history for the delayed inspection. A [separate test](test_gate.py) commits revocation on another connection while leaving the challenge pending. Missing replies in this trial explicitly consume the challenge at the issuer. If an abort never arrives, a pending operation could still complete before revocation or expiry. Treat unresolved outcomes as blocked.

The ordering point is the issuer transaction, not arrival of a revocation request or downstream observation of the result. A prior decision may still reach a caller later. It never serves as an access token. The partitioned store can receive quarantine bytes until stopped. Existing bytes are not erased by revocation. The attestation is a point-in-time observation and cannot guarantee continuing object integrity. This rehearsal uses a trusted controller, same-host monotonic clock, local identities, SQLite and one fixed policy. It models dropped messages, not a real network outage. No independent storage, production failure recovery, customer data or user-facing delivery was exercised.

Platform, Security and QA should define the permitted revocation point and retention policy, partition independently administered services on both sides of commit, and verify delayed status handling, durable audit history, deletion and failover on newly rendered artifacts. Stop on any stale access, uncertain commit, untracked quarantine object or disagreement between verifier and issuer.
