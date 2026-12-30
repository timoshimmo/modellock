from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from harness.r10.publication import trial as t


class PrivateIndex(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name) / "trial.db"
        t.initialize(self.path)

    def denied(self):
        state = t.inspect(self.path)
        self.assertEqual(state["inspection"], "BLOCKED")
        self.assertEqual(state["delivery"], "BLOCKED")

    def test_duplicate_insert(self):
        t.apply(self.path, "index")
        with self.assertRaises(ValueError):
            t.apply(self.path, "index")
        self.assertEqual(t.inspect(self.path)["history"], ["index"])

    def test_revocation_before_first_insert(self):
        for action in ("stop", "revoke"):
            t.apply(self.path, action)
            with self.assertRaises(ValueError):
                t.apply(self.path, "index")
            self.denied()
            self.assertEqual(t.inspect(self.path)["records"], 0)

    def test_incomplete_staging(self):
        with patch.object(t, "SOURCE", self.path.parent):
            with self.assertRaises(FileNotFoundError):
                t.apply(self.path, "index")
        self.denied()
        self.assertEqual(t.inspect(self.path)["history"], [])

    def test_corrupt_private_bytes_and_history(self):
        t.apply(self.path, "index")
        for statement in (
            "UPDATE record SET plate=x'00'",
            "UPDATE record SET report=x'00'",
            "DELETE FROM journal",
            "DELETE FROM policy",
            "DELETE FROM record",
        ):
            with self.subTest(statement=statement):
                with t.locked(self.path) as db:
                    db.execute(statement)
                    db.commit()
                self.denied()
                self.path = self.path.with_name("next-" + self.path.name)
                t.initialize(self.path)
                t.apply(self.path, "index")

    def test_acknowledged_stop(self):
        self.assertEqual(t.accept_stop(self.path), t.REPORT)
        with self.assertRaises(ValueError):
            t.apply(self.path, "index")
        self.assertEqual(t.recover(self.path)["state"], "REVOKED")
        self.assertEqual(t.accept_stop(self.path), t.REPORT)
        self.assertEqual(t.recover(self.path)["history"], ["stop", "revoke"])

    def test_unconfirmed_request(self):
        t.apply(self.path, "index")
        with self.assertRaises(ValueError):
            t.recover(self.path)
        with t.locked(self.path) as db:
            db.execute("DELETE FROM request")
            db.commit()
        self.denied()

    def test_missing_file(self):
        self.path = self.path.with_name("absent.db")
        self.denied()
        self.assertFalse(self.path.exists())

    def test_pending_writer(self):
        t.apply(self.path, "index")
        with t.locked(self.path):
            self.denied()
        state = t.inspect(self.path)
        self.assertEqual(state["inspection"], "PRIVATE_MATCH")
        self.assertEqual(state["delivery"], "BLOCKED")
