# Synthetic Stage 1 custody rehearsal

Local evidence for VER-FR-008 / VER-QA-008 and VER-FR-009 / VER-QA-009, Prompt 14 row 12. Delivery remains **BLOCKED**. Only run on a quiescent, public synthetic Atrium 01 archive and its corresponding checkout. Requires the [Stage 1 dependencies](../../../../docs/stage-1/README.md) plus Python `cryptography` (tested with 50.0.0).

```sh
python -B -m unittest -v harness.stage1.r3.custody.test_receipt
python -B -m harness.stage1.r3.custody harness/stage1/r3/run
```

The CLI takes a read-only snapshot of exactly 21 named regular files. It rejects direct symlinks, hard links, empty files and files over 8 MiB. Before signing it rejects duplicate JSON keys, verifies each screenshot as a static RGB PNG at its expected viewport width and decodes it within a 12,000-row limit. It compares both reports to the source, facts, 11 workers, baseline, audit, manifest, captures and images. It replays the snapshot through the [local project verifier](../../replay.py) in a temporary store before signing. Assertions must be enabled. A denial returns exit 2.

The [verifier](receipt.py) fixes the project, SHA-256 maps of the 21 files and 18 checkout references, schema, audience, scope, blocked delivery, public key fingerprint, random challenge and 60-second validity window. Both size and time limits are experimental. A disposable Ed25519 signer signs the canonical JSON bytes. The signature is detached. The verifier receives the public key and a set of revoked key or receipt digests separately. It verifies the signature, compares exact canonical bytes and rereads the bundle and build. Each challenge allows one attempt, including failures and concurrent calls. No keys or signatures persist.

The printed digest covers the stable project, build and file maps. For repeat verification add `--expected` followed by the digest from a trusted initial review. Without that pin the local archive establishes the initial reference, so a previously substituted screenshot can enter the snapshot. A successful rehearsal demonstrates local byte consistency. It cannot prove the UI was witnessed, the build ran independently or the OS owner preserved the original records.

## R2 control

To repeat against frozen R2, run these commands from the current repository root.

```sh
scratch=$(mktemp -d)
git archive bd9549c prototype harness/stage1 harness/lab06 harness/lab09 | tar -x -C "$scratch"
mkdir -p "$scratch/harness/stage1/r3"
cp -r harness/stage1/r3/custody "$scratch/harness/stage1/r3/"
cd "$scratch"
ML_CUSTODY_RUN=harness/stage1/r2/run python -B -m unittest -v harness.stage1.r3.custody.test_receipt
python -B -m harness.stage1.r3.custody harness/stage1/r2/run --expected a3f087eba661e612f77c4aba87b641edc59f4a2467ef771b3512d3679dbd408b
python -B -m harness.stage1.r3.custody harness/stage1/r2/run --expected invalid
```

Nine original tests passed on R2, including re-signed substitutions, duplicate fields, revocation, expiry and replay. Both captures and the pinned digest matched. The last command returned 2 with `REFERENCE_DIGEST`.

Platform and Security still need an independent custodian, authenticated trust distribution, trusted time, durable replay controls and witnessed revocation and restoration exercises. Technical Lead, Product and QA review remains pending. This process owns both sides and assumes stable local paths. Never use it to grant access, accept private files or advance a release.
