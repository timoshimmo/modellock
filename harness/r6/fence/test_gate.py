"""Supplement the live pipe campaign with isolated ordering tests."""

from pathlib import Path
from tempfile import TemporaryDirectory
import contextlib
import sqlite3
import unittest
from unittest.mock import patch

from cryptography.exceptions import InvalidSignature
from harness.r6.fence.gate import Gate, bootstrap
from harness.r5.publication.trial import SOURCE, REPORT


class Ordering(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.enterContext(contextlib.chdir(folder))
        self.path = Path("policy.db")
        bootstrap(self.path)
        actors = {role: Gate(role) for role in ("issuer", "store", "verifier")}
        self.issuer, self.store, verifier = actors.values()
        self.addCleanup(self.issuer.db.close)
        self.addCleanup(self.store.db.close)
        for actor in actors.values():
            actor.configure({role: w.public for role, w in actors.items()})
        self.proof = verifier.dispatch("verify", source=SOURCE, report=REPORT)

    def ticket(self):
        return self.issuer.dispatch("open", method="record", proof=self.proof)

    def receipt(self):
        return self.store.dispatch("attest", request=self.ticket(), report=REPORT)

    def finish(self, receipt):
        return self.issuer.dispatch("finish", receipt=receipt, proof=self.proof)

    def test_persisted_revoke(self):
        receipt = self.receipt()
        # Separate connection commits revocation while the challenge remains live.
        with contextlib.closing(sqlite3.connect(self.path)) as db:
            with db:
                db.execute("UPDATE policy SET revoked=1")
        with self.assertRaises(ValueError):
            self.finish(receipt)
        self.assertEqual(self.issuer.dispatch("state")["indexed"], 0)

    def test_expiry(self):
        receipt = self.receipt()
        with patch(
            "time.monotonic_ns", return_value=receipt["body"]["data"]["expires"]
        ):
            with self.assertRaises(ValueError):
                self.finish(receipt)

    def test_replaced(self):
        old, new = self.receipt(), self.receipt()
        for receipt in (old, new):
            with self.assertRaises(ValueError):
                self.finish(receipt)

    def test_altered(self):
        receipt = self.receipt()
        receipt["body"]["data"]["method"] = "inspect"
        with self.assertRaises(InvalidSignature):
            self.finish(receipt)

    def test_revoked_quarantine(self):
        ticket = self.ticket()
        self.issuer.dispatch("revoke")
        receipt = self.store.dispatch("attest", request=ticket, report=REPORT)
        with self.assertRaises(ValueError):
            self.finish(receipt)
        self.assertEqual(
            self.store.db.execute("SELECT count(*) FROM objects").fetchone()[0], 1
        )
        self.assertEqual(self.issuer.dispatch("state")["indexed"], 0)

    def test_no_reset(self):
        with self.assertRaises(FileExistsError):
            bootstrap(self.path)
        with TemporaryDirectory() as directory, contextlib.chdir(directory):
            with self.assertRaises(sqlite3.OperationalError):
                Gate("issuer")
