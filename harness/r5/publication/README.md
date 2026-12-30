# R5 private report gate · E06 and E07, Prompt 10 criterion 10

The [trial](trial.py) exercises separate issuer, verifier and store processes on one Linux host. RND-FR-008/012/013, GEO-FR-010/011 and VER-FR-009/010 remain under review. This extends the [R3 private publisher](../../r3/publication/README.md) with a transport and trust experiment. It does not replace the R3 revision and rollback checks. External delivery stays **BLOCKED**.

## What runs

Each [service](service.py) generates its own ephemeral Ed25519 key inside a new Python interpreter in a distinct temporary working directory. The local trusted parent supplies public pins over private pipes once. A digest of all three public identities defines the epoch. The issuer and verifier hold separate in-memory state. Only the store opens the trial object database. A restart rotates identity and requires the whole group to bootstrap again before new grants work.

The verifier checks the exact hashes of the [source capture](../../r4/FX01/source.json) and [observation](../../r4/FX01/native.json) against the R4 FX01 repeat and checks recorded geometry fields. Its signed statement means only that those captures matched. The test issues no user approvals and verifies no external model. Every statement binds the project, revision, profile, digests, epoch and purpose. The issuer checks the signed verifier statement and the store's signed one-use challenge before approving a private insert or inspection. The store checks both signatures, the current method, nonce and a proposed local 15-second challenge lifetime. Rejected completions consume the nonce. A unique epoch key permits one private report insertion. Inspection checks the digest and returns status only.

The parent simulates message loss by withholding a permission, completing with no reply, then releasing the held permission. It also delays otherwise valid grants until after revocation. The issuer stops new permissions, signs a fence, and verifies the store's signed acknowledgement after the store clears pending work and disables operations. Old bytes survive a forced store process kill in temporary SQLite storage but cannot pass the next epoch's read. No private keys are exported. Temporary directories are discarded after the run.

## Reproduce

From the repository root with Python 3.12 and cryptography 50.0.0 in the interpreter environment, run

```sh
python -B -m unittest discover -s harness/r5/publication -q
python -B harness/r5/publication/trial.py | cmp - harness/r5/publication/evidence.json
```

The [28 observations](evidence.json) include one private stored report, one successful private inspection, retained historical count after restart, and denials of delayed insertion, delayed inspection, substituted role, duplicate, incomplete and stale evidence. Tests also check exact expiry, replaced challenges, duplicate pins, missing acknowledgements and altered stored bytes. The summary omits volatile process IDs, keys, nonces and signatures. It is replay evidence only.

## External challenge and limits

The revocation boundary is store fencing. A previously authorized operation could still complete **before** its fence arrives, including during a partition. Never acknowledge a completed revocation until the store acknowledgement is checked. Platform and Security must decide the allowed ordering and outage semantics. Repeat under independent host identities, independently managed keys, separate access-controlled storage and a real network partition. Delay both permissions and fences around commit, rotate one key, interrupt durable writes, challenge cross-tenant reads and reconcile signed receipts with the object journal. Stop on unaccounted bytes, accepted stale evidence, ambiguous authority or missing custody. Keep all outputs private pending independent QA and human approval.

Same-host processes share a Unix account and trust the bootstrap parent. Separate working directories do not enforce filesystem isolation. No distributed consensus, durable key service, remote object-store durability, audited production identities, client delivery or independent verification was exercised.
