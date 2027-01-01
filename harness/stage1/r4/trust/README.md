# Stage 1 R4 • Local receipt ledger

Prompt 14 row 12 • VER-FR-008 / VER-QA-008 and VER-FR-009 / VER-QA-009. **Delivery BLOCKED.** This experiment uses the public synthetic Atrium 01 bundle only. Use the Stage 1 dependencies, Python with SQLite 3.37+ and `cryptography` (tested with 50.0.0). Run from the repository root with assertions enabled.

```sh
python -B -m unittest -v harness.stage1.r4.trust.test_ledger
python -B -m harness.stage1.r4.trust | diff -u harness/stage1/r4/trust/evidence.json -
```

The CLI expects the reviewed R4 SHA-256 digest in `digest.txt` beside this file. The [R3 custody procedure](../../r3/custody/README.md) prints that digest when run against `harness/stage1/r4/run` with the matching build. Preserve the reviewed value separately. Stop on mismatch. Never automatically repin a changed archive.

The [trial](rehearse.py) validates and replays both reports on a snapshot before signing. The digest covers the project, 21 file hashes and 18 build hashes. The verifier rechecks the bundle at issuance and verification. It fixes the public key, schema, audience, scope, blocked delivery, nonce, digest and 60-second experimental validity window. A disposable Ed25519 signer signs only the exact canonical bytes. Fresh interpreter processes receive the public key, detached signature and request. The private key stays in the parent.

The [ledger](ledger.py) uses a new SQLite connection per operation. A write lock serializes revocation, issuance and verification. Each known unused challenge is consumed on a committed success or denial. Even a failed signature retires it. A verifier clock reading below the last committed reading is denied across challenges, including after expiry. The verifier returns a match only after commit. Missing storage is denied and initialization cannot reset an existing ledger. A storage failure before commit may leave an unused challenge. The caller must withhold delivery in every case.

Two concurrent processes must yield one match and one replay denial. A subsequent fresh process must deny replay. Both key and individual receipt revocations must survive reopening. An unaffected receipt and a fresh challenge with a replacement key must match. The JSON omits random identifiers and signatures for reproducibility. Capture replay diagnostics go to stderr.

## Frozen R3 control

Eight tests passed and [the control](control-r3.json) reproduced on c65561c. Use that checkout's build with the current rehearsal code.

```sh
scratch=$(mktemp -d)
git archive c65561c prototype harness/stage1 harness/lab06 harness/lab09 | tar -x -C "$scratch"
mkdir -p "$scratch/harness/stage1/r4"
cp -r harness/stage1/r4/trust "$scratch/harness/stage1/r4/"
cd "$scratch"
ML_TRUST_REVISION=r3 python -B -m unittest -v harness.stage1.r4.trust.test_ledger
ML_TRUST_REVISION=r3 python -B -m harness.stage1.r4.trust | diff -u harness/stage1/r4/trust/control-r3.json -
```

This is a single-host rehearsal with a virtual clock and temporary database. It assumes a stable checkout and trusted local owner. Database rollback by that owner, storage loss, time authenticity and external witness identity remain unresolved. Platform and Security still need independent administration, authenticated pin and key distribution, trusted time, protected storage and witnessed revocation and restore drills. Technical Lead, Product and QA approval remains pending.
