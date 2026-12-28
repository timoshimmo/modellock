"""Small transaction tests. Synthetic byte markers are not parsed or route evidence."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import threading
import unittest

from versions import Ledger, demo, digest


class LedgerTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.now = 1
        self.actor = "owner"
        self.files = {
            "model.fbx": b"synthetic model",
            "texture.png": b"synthetic asset",
        }
        snapshot = json.loads(
            (Path(__file__).resolve().parents[1] / "lab07/scene.json").read_bytes()
        )
        source = snapshot["source"]
        observed = source["metadata"]["observed"]
        source["sha256"] = observed["sha256"] = sha256(
            self.files["model.fbx"]
        ).hexdigest()
        observed["bytes"] = len(self.files["model.fbx"])
        observed["texture_sha256"] = sha256(self.files["texture.png"]).hexdigest()
        snapshot["scene"]["assets"][0]["sha256"] = observed["texture_sha256"]
        del snapshot["baseline"]
        self.manifest = {"baseline": digest([snapshot, None]), "protected": ["mesh"]}
        snapshot["baseline"] = {"id": self.manifest["baseline"], "previous": None}
        self.snapshot = snapshot
        self.db = Ledger(self.root / "test.sqlite", clock=lambda: self.now)
        self.db.create(snapshot, self.manifest, self.files, self.actor)
        unit = next(o for o in snapshot["scene"]["objects"] if o["name"] == "UnitA")
        self.op = {"objectId": unit["id"], "slot": 0, "tint": [0.1, 0.2, 0.3]}

    def approved(self, **changes):
        plan = self.db.propose(self.actor, dict(self.op, **changes), 10)
        return plan, self.db.approve(self.actor, plan)

    def test_demo(self):
        audit, overlays = demo(self.root, self.snapshot, self.manifest, self.files)
        self.assertEqual(overlays, [dict(self.op, tint=[0.2, 0.4, 0.6])])
        self.assertEqual([r["parent"] for r in audit["history"]], [None, 0, 1])
        self.assertEqual(audit["history"][2]["overlays"], [])
        self.assertEqual(len(set(audit["sceneDigests"])), 1)
        self.assertTrue(audit["immutable"])

    def test_wrong_source_or_baseline(self):
        other = Ledger(self.root / "invalid.sqlite")
        for filename in self.files:
            with self.assertRaises(ValueError):
                other.create(
                    self.snapshot,
                    self.manifest,
                    {**self.files, filename: b"wrong"},
                    self.actor,
                )
        with self.assertRaises(ValueError):
            other.create(self.snapshot, {"baseline": "wrong"}, self.files, self.actor)
        self.snapshot["scene"]["objects"][0]["world"][3] += 1
        with self.assertRaises(ValueError):
            other.create(self.snapshot, self.manifest, self.files, self.actor)
        self.assertFalse(other.path.exists())

    def test_immutable_storage(self):
        with closing(self.db.connect()) as db:
            for table in ("archive", "history"):
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute(f"DELETE FROM {table}")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE archive SET data=x'01'")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute(
                    "INSERT OR REPLACE INTO archive VALUES (?,?)",
                    ("snapshot", b"changed"),
                )
            for key, value in self.files.items():
                self.assertEqual(
                    db.execute(
                        "SELECT data FROM archive WHERE name=?", (key,)
                    ).fetchone()[0],
                    value,
                )

    def test_strict_denial(self):
        for patch in (
            {"geometry": []},
            {"camera": True},
            {"displacement": True},
            {"slot": -1},
            {"slot": True},
            {"objectId": "unknown"},
            {"tint": [0, 2, 0]},
        ):
            with self.assertRaises(ValueError):
                self.approved(**patch)

    def test_approval_scope(self):
        plan, token = self.approved()
        for field in (
            "project",
            "baseline",
            "actor",
            "operation",
            "permission",
            "policy",
            "version",
            "head",
            "after",
            "manifest",
        ):
            with self.assertRaises(ValueError):
                self.db.commit(self.actor, dict(plan, **{field: "changed"}), token, "k")
        with self.assertRaises(PermissionError):
            self.db.commit("other", plan, token, "k")
        self.db.policy = "different"
        with self.assertRaises(ValueError):
            self.db.commit(self.actor, plan, token, "k")
        self.assertEqual(len(self.db.inspect()["history"]), 1)

    def test_revoked_and_expired(self):
        p, t = self.approved()
        self.db.revoke(self.actor, t)
        with self.assertRaisesRegex(ValueError, "revoked"):
            self.db.commit(self.actor, p, t, "k")
        p, t = self.approved(slot=1)
        self.now = 10
        with self.assertRaisesRegex(ValueError, "expired"):
            self.db.commit(self.actor, p, t, "k")

    def test_interruption_replay_and_conflict(self):
        p, t = self.approved()
        with self.assertRaises(InterruptedError):
            self.db.commit(self.actor, p, t, "k", interrupt=True)
        self.assertEqual(len(self.db.inspect()["history"]), 1)
        for _ in range(2):
            self.assertEqual(self.db.commit(self.actor, p, t, "k"), 1)
        with self.assertRaisesRegex(ValueError, "stale"):
            self.db.commit(self.actor, p, t, "another")
        q, u = self.approved(slot=1)
        with self.assertRaisesRegex(ValueError, "conflicting"):
            self.db.commit(self.actor, q, u, "k")
        self.assertEqual(len(self.db.inspect()["history"]), 2)

    def test_concurrent_restore_and_tint(self):
        self.db.commit(self.actor, *self.approved(), "initial")
        restore = self.db.propose(self.actor, {"restore": 0}, 10)
        jobs = [
            (*self.approved(slot=1), "edit"),
            (restore, self.db.approve(self.actor, restore), "restore"),
        ]
        barrier = threading.Barrier(2, timeout=5)

        def submit(job):
            barrier.wait()
            try:
                return self.db.commit(self.actor, *job)
            except ValueError as exc:
                return str(exc)

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(list(pool.map(submit, jobs)), [2, "stale"])
        self.assertEqual(len(self.db.inspect()["history"]), 3)


if __name__ == "__main__":
    unittest.main()
