from contextlib import closing
from dataclasses import replace
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase

from prototype import pipeline
from prototype.jobs import Denied, encode
from .lease import Queue, marker
from .rehearse import rehearse


class LeaseTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.q = Queue(Path(directory.name) / "control.db")
        self.request = {k: self.q.original[k] for k in pipeline.Request.__annotations__}
        self.identity = self.q.submit(self.request)
        self.owner = self.q.claim("a")
        self.message = marker(self.q.original)

    def reject(self, code, fn, *args):
        before = self.q.inspect()
        with self.assertRaisesRegex(Denied, "^" + code + "$"):
            fn(*args)
        self.assertEqual(before, self.q.inspect())

    def verifying(self):
        self.q.signal(self.owner, "RENDERING")
        self.q.signal(self.owner, "VERIFYING")

    def test_admission(self):
        for key, value in (
            ("view", "Changed"),
            ("version", True),
            ("project", "other"),
            ("profile", "other"),
        ):
            self.reject(
                "JOB_MISMATCH", self.q.submit, dict(self.request, **{key: value})
            )
        with closing(sqlite3.connect(self.q.path)) as db, db:
            altered = dict(self.q.inspect()[0], binding="other")
            db.execute("UPDATE queue SET job=?", (encode(altered),))
        with self.assertRaisesRegex(Denied, "JOB_MISMATCH"):
            Queue(self.q.path).claim("b")

    def test_owner_and_transition(self):
        self.reject(
            "INVALID_TRANSITION", self.q.signal, self.owner, "COMPLETE", self.message
        )
        self.reject("INVALID_SIGNAL", self.q.signal, self.owner, "QUEUED")
        self.verifying()
        self.reject("INVALID_MARKER", self.q.signal, self.owner, "COMPLETE", "other")
        for field, value in (("job", "other"), ("generation", True), ("worker", "b")):
            forged = replace(self.owner, **{field: value})
            self.reject(
                "STALE_WORKER" if field == "worker" else "STALE_ATTEMPT",
                self.q.signal,
                forged,
                "COMPLETE",
                self.message,
            )

    def test_renew_and_expire_inclusive(self):
        self.verifying()
        self.q.elapse(pipeline.CLAIM_SECONDS - 1)
        self.q.signal(self.owner, "HEARTBEAT")
        self.q.elapse(1)
        self.reject("NOT_EXPIRED", self.q.expire)
        self.q.elapse(pipeline.CLAIM_SECONDS - 1)
        for status, payload in (
            ("COMPLETE", self.message),
            ("FAILED", "WORKER_CRASH"),
            ("HEARTBEAT", ""),
        ):
            self.reject("LEASE_LOST", self.q.signal, self.owner, status, payload)
        self.q.expire()
        self.reject("NOT_EXPIRED", self.q.expire)

    def test_cancel(self):
        self.verifying()
        self.q.control(self.identity, 1, "CANCELLED")
        self.reject("LEASE_LOST", self.q.signal, self.owner, "COMPLETE", self.message)
        self.reject("RETRY_DENIED", self.q.control, self.identity, 1, "QUEUED")
        self.assertEqual(self.q.inspect()[1], [])

    def test_capacity_loss_and_retry_cap(self):
        self.q.signal(self.owner, "FAILED", "CAPACITY_UNAVAILABLE")
        self.q.control(self.identity, 1, "QUEUED")
        retry = self.q.claim("a")
        self.reject(
            "STALE_ATTEMPT", self.q.signal, self.owner, "FAILED", "WORKER_CRASH"
        )
        self.reject("STALE_ATTEMPT", self.q.control, self.identity, 1, "CANCELLED")
        self.q.signal(retry, "FAILED", "WORKER_CRASH")
        self.reject("RETRY_DENIED", self.q.control, self.identity, 2, "QUEUED")
        self.assertEqual(self.q.inspect()[1], [])

    def test_failed_verification(self):
        self.verifying()
        self.q.signal(self.owner, "FAILED", "VERIFICATION_BLOCKED")
        self.reject("RETRY_DENIED", self.q.control, self.identity, 1, "QUEUED")
        self.assertEqual(self.q.inspect()[1], [])

    def test_atomic_usage_and_replay_conflict(self):
        self.verifying()
        before = self.q.inspect()
        with closing(sqlite3.connect(self.q.path)) as db:
            db.execute("""CREATE TRIGGER outage BEFORE INSERT ON usage
                        BEGIN SELECT RAISE(ABORT,'ledger outage'); END""")
            with self.assertRaisesRegex(sqlite3.IntegrityError, "ledger outage"):
                self.q.signal(self.owner, "COMPLETE", self.message)
            self.assertEqual(before, self.q.inspect())
            db.execute("DROP TRIGGER outage")
        self.q.signal(self.owner, "COMPLETE", self.message)
        self.reject("REPLAY_CONFLICT", self.q.signal, self.owner, "COMPLETE", "other")
        self.reject("LEASE_LOST", self.q.signal, self.owner, "FAILED", "WORKER_CRASH")
        self.assertEqual(len(self.q.inspect()[1]), 1)

    def test_restart_checks_ledger(self):
        self.verifying()
        self.q.signal(self.owner, "COMPLETE", self.message)
        self.q.elapse(pipeline.CLAIM_SECONDS)
        self.assertEqual(
            Queue(self.q.path).signal(self.owner, "COMPLETE", self.message), "DUPLICATE"
        )
        with closing(sqlite3.connect(self.q.path)) as db, db:
            db.execute("UPDATE usage SET generation=2")
        with self.assertRaisesRegex(Denied, "LEDGER_MISMATCH"):
            Queue(self.q.path).submit(self.request)

    def test_process_rehearsal(self):
        expected = json.loads(Path(__file__).with_name("metrics.json").read_bytes())
        self.assertEqual(json.loads(encode(rehearse())), expected)
