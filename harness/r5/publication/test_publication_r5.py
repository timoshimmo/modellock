import json
from pathlib import Path
import unittest
from unittest.mock import patch

from service import Service
from trial import campaign, SOURCE, REPORT


class Protocol(unittest.TestCase):
    def setUp(self):
        self.store = Service("store", ":memory:")
        self.addCleanup(self.store.db.close)
        self.issuer = Service("issuer")
        self.verifier = Service("verifier")
        peers = (self.store, self.issuer, self.verifier)
        self.pins = {s.role: s.public for s in peers}
        for s in peers:
            s.configure(self.pins)
        self.proof = self.verifier.dispatch("verify", source=SOURCE, report=REPORT)

    def issue(self):
        self.challenge = self.store.dispatch("challenge", method="put")
        return self.issuer.dispatch(
            "approve", proof=self.proof, challenge=self.challenge
        )

    def complete(self, permission):
        return self.store.dispatch(
            "complete", permission=permission, proof=self.proof, report=REPORT
        )

    def test_exact_expiry(self):
        permission = self.issue()
        with patch(
            "service.time.monotonic_ns",
            return_value=self.challenge["body"]["data"]["deadline"],
        ):
            with self.assertRaises(ValueError):
                self.complete(permission)
        self.assertEqual(self.store.dispatch("count"), 0)

    def test_replaced_challenge(self):
        first = self.issue()
        second = self.issue()
        for ticket in (first, second):
            with self.assertRaises(ValueError):
                self.complete(ticket)
        self.assertEqual(self.store.dispatch("count"), 0)

    def test_duplicate_identities(self):
        with self.assertRaises(ValueError):
            self.store.configure(dict(self.pins, issuer=self.verifier.public))

    def test_trust_ordering(self):
        self.issuer.dispatch("revoke")
        with self.assertRaises(KeyError):
            self.issuer.dispatch("confirm")
        with self.assertRaises(ValueError):
            self.issue()

    def test_corrupted_history(self):
        self.complete(self.issue())
        self.store.db.execute("UPDATE objects SET payload='changed'")
        challenge = self.store.dispatch("challenge", method="inspect")
        permission = self.issuer.dispatch(
            "approve", proof=self.proof, challenge=challenge
        )
        with self.assertRaises(ValueError):
            self.complete(permission)

    def test_real_processes(self):
        self.assertEqual(
            campaign(),
            json.loads(Path(__file__).with_name("evidence.json").read_text()),
        )
