import json
from dataclasses import replace
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from unittest import TestCase

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from .ledger import Denied, TTL, canonical, digest, key_id
from .rehearse import NOW, attempt, fixture, fresh_processes, signed


class LedgerTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.signer = Ed25519PrivateKey.generate()
        self.db = fixture(Path(tmp.name) / "ledger.db", self.signer.public_key())
        self.db.initialize()

    def issue(self):
        return signed(self.db, self.signer)

    def test_concurrent_processes_and_restart(self):
        response = self.issue()
        self.assertEqual(fresh_processes(self.db, response, 2), ["MATCH", "REPLAY"])
        self.assertEqual(fresh_processes(self.db, response), ["REPLAY"])

    def test_revocation_persistence(self):
        first, second, third = [self.issue() for _ in range(3)]
        for _ in range(2):
            self.db.revoke("receipt", digest(first[1]))
        self.assertEqual(fresh_processes(self.db, first), ["REVOKED"])
        self.assertEqual(attempt(self.db, first), "REPLAY")
        self.assertEqual(attempt(self.db, second), "MATCH")
        self.db.revoke("key", key_id(self.db.key))
        self.assertEqual(fresh_processes(self.db, third), ["REVOKED"])
        with self.assertRaisesRegex(Denied, "REVOKED"):
            self.issue()

    def test_expiry_and_rollback(self):
        early, valid, expired, rollback = [self.issue() for _ in range(4)]
        before = replace(self.db, clock=lambda: NOW - 1)
        last = replace(self.db, clock=lambda: NOW + TTL - 1)
        after = replace(self.db, clock=lambda: NOW + TTL)
        self.assertEqual(attempt(before, early), "CLOCK_ROLLBACK")
        self.assertEqual(attempt(last, valid), "MATCH")
        self.assertEqual(attempt(after, expired), "EXPIRED")
        self.assertEqual(attempt(self.db, expired), "REPLAY")
        self.assertEqual(attempt(last, rollback), "CLOCK_ROLLBACK")
        self.assertEqual(attempt(after, rollback), "REPLAY")
        with self.assertRaisesRegex(Denied, "CLOCK_ROLLBACK"):
            self.issue()

    def test_malformed_clock(self):
        for now in (True, None, -1, 2**63, float("nan")):
            response = self.issue()
            self.assertEqual(
                attempt(replace(self.db, clock=lambda: now), response), "INVALID_TIME"
            )
            self.assertEqual(attempt(self.db, response), "REPLAY")

    def test_re_signed_substitution(self):
        for field in (
            "scope",
            "audience",
            "delivery",
            "issued",
            "expires",
            "key",
            "challenge",
            "schema",
            "bundle",
            "extra",
        ):
            original = self.issue()
            nonce, body, _ = original
            changed = canonical({**json.loads(body), field: "other"})
            self.assertEqual(
                attempt(self.db, (nonce, changed, self.signer.sign(changed))),
                "CONTEXT_MISMATCH",
            )
            self.assertEqual(attempt(self.db, original), "REPLAY")

    def test_forged_and_missing(self):
        original = self.issue()
        nonce, body, _ = original
        self.assertEqual(attempt(self.db, ("0" * 64, body, None)), "UNKNOWN_CHALLENGE")
        sig = Ed25519PrivateKey.generate().sign(body)
        self.assertEqual(attempt(self.db, (nonce, body, sig)), "BAD_SIGNATURE")
        self.assertEqual(attempt(self.db, original), "REPLAY")
        self.assertEqual(
            attempt(self.db, (*self.issue()[:2], None)), "CONTEXT_MISMATCH"
        )

    def test_pin_and_reread(self):
        with self.assertRaisesRegex(Denied, "REFERENCE_DIGEST"):
            replace(self.db, pin="0" * 64).issue()
        copy = copytree(self.db.folder, self.db.path.parent / "copy")
        response = self.issue()
        (copy / "phone.png").write_bytes((copy / "approval.png").read_bytes())
        self.assertEqual(
            attempt(replace(self.db, folder=copy), response), "REFERENCE_DIGEST"
        )
        self.assertEqual(attempt(self.db, response), "REPLAY")

    def test_no_silent_reinitialization(self):
        response = self.issue()
        self.assertEqual(attempt(self.db, response), "MATCH")
        with self.assertRaisesRegex(Denied, "STORAGE"):
            self.db.initialize()
        self.assertEqual(attempt(self.db, response), "REPLAY")
        missing = self.db.path.with_suffix(".missing")
        self.assertEqual(attempt(replace(self.db, path=missing), response), "STORAGE")
        self.assertFalse(missing.exists())
