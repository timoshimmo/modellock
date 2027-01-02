"""Repeatable diagnostics with disposable keys, a temporary ledger and virtual time."""

from contextlib import redirect_stdout
from dataclasses import replace
from multiprocessing import get_context
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

from harness.stage1.r3.custody.receipt import (
    TTL,
    Denied,
    canonical,
    describe,
    digest,
    snapshot,
    validate_contents,
)
from harness.stage1.replay import replay
from .ledger import Ledger, fingerprint, key_id


HERE = Path(__file__).resolve().parent
REVISION = os.environ.get("ML_TRUST_REVISION", "r4")
RUN, PIN = {
    "r3": (HERE.parents[1] / "r3/run", HERE.parents[1] / "r3/custody/digest.txt"),
    "r4": (HERE.parent / "run", HERE / "digest.txt"),
    "r5": (HERE.parents[1] / "r5/run", HERE.parents[1] / "r5/trust/digest.txt"),
    "r6": (HERE.parents[1] / "r6/run", HERE.parents[1] / "r6/trust/digest.txt"),
}[REVISION]
NOW = 1000


def fixture(path, key):
    try:
        pin = fingerprint(PIN.read_text().strip())
    except (OSError, UnicodeError) as exc:
        raise Denied("REFERENCE_DIGEST") from exc
    return Ledger(path, RUN, pin, key, lambda: NOW)


def signed(ledger, signer):
    nonce, body = ledger.issue()
    return nonce, body, signer.sign(body)


def attempt(ledger, response):
    try:
        ledger.verify(*response)
    except Denied as exc:
        return str(exc)
    return "MATCH"


def worker(barrier, output, path, public, response):
    verifier = fixture(path, Ed25519PublicKey.from_public_bytes(public))
    barrier.wait(timeout=30)
    output.put(attempt(verifier, response))


def fresh_processes(ledger, response, count=1):
    # Spawn independent interpreters. Only public material crosses the boundary.
    ctx = get_context("spawn")
    barrier, output = ctx.Barrier(count), ctx.Queue()
    public = ledger.key.public_bytes_raw()
    children = [
        ctx.Process(
            target=worker, args=(barrier, output, ledger.path, public, response)
        )
        for _ in range(count)
    ]
    try:
        for child in children:
            child.start()
        for child in children:
            child.join(45)
            if child.exitcode != 0:
                raise Denied("WORKER")
        return sorted(output.get(timeout=5) for _ in children)
    finally:
        for child in children:
            if child.is_alive():
                child.terminate()
                child.join()
        output.close()


def rehearse():
    if not __debug__:
        raise Denied("REPLAY_REQUIRES_ASSERTIONS")
    with TemporaryDirectory() as tmp:
        signer = Ed25519PrivateKey.generate()
        ledger = fixture(Path(tmp) / "trial.db", signer.public_key())
        data = snapshot(RUN)
        description = describe(data)
        if digest(canonical(description)) != ledger.pin:
            raise Denied("REFERENCE_DIGEST")
        validate_contents(data)
        copy = Path(tmp) / "snapshot"
        copy.mkdir()
        for name, raw in data.items():
            (copy / name).write_bytes(raw)
        with redirect_stdout(sys.stderr):
            replay(copy)
        ledger.initialize()
        race = signed(ledger, signer)
        results = {
            "race": fresh_processes(ledger, race, 2),
            "restart": fresh_processes(ledger, race),
        }
        revoked = signed(ledger, signer)
        ledger.revoke("receipt", digest(revoked[1]))
        results["receiptRevoked"] = fresh_processes(ledger, revoked)
        current = signed(ledger, signer)
        results["otherReceipt"] = attempt(ledger, current)
        signed_before_key_revocation = signed(ledger, signer)
        ledger.revoke("key", key_id(ledger.key))
        results["keyRevoked"] = fresh_processes(ledger, signed_before_key_revocation)
        replacement = Ed25519PrivateKey.generate()
        rotated = replace(ledger, key=replacement.public_key())
        expiry, rollback = [signed(rotated, replacement) for _ in range(2)]
        later = replace(rotated, clock=lambda: NOW + TTL)
        results["expiry"] = attempt(later, expiry)
        results["expiredRetry"] = attempt(rotated, expiry)
        results["rollback"] = attempt(rotated, rollback)
        results["replacementKey"] = attempt(later, signed(later, replacement))
        assert results == {
            "race": ["MATCH", "REPLAY"],
            "restart": ["REPLAY"],
            "receiptRevoked": ["REVOKED"],
            "otherReceipt": "MATCH",
            "keyRevoked": ["REVOKED"],
            "expiry": "EXPIRED",
            "expiredRetry": "REPLAY",
            "rollback": "CLOCK_ROLLBACK",
            "replacementKey": "MATCH",
        }, results
        return dict(
            schema="stage1-synthetic-trust/1",
            revision=REVISION,
            bundle=ledger.pin,
            files=len(data),
            buildInputs=len(description["build"]),
            clock="virtual",
            lifetimeSeconds=TTL,
            delivery="BLOCKED",
            results=results,
        )
