"""Policy and local event replay, using the pinned candidate at the adapter boundary."""

import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from prototype import jobs
from prototype.project import Project, protected, context
from prototype import approval

ROOM = json.loads((jobs.ROOT / "importer/expected.json").read_bytes())


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "demo.db"
        self.p = Project(self.path)
        self.addCleanup(self.p.db.close)
        self.s = self.p.state()

    def change(self, action, raw=b"", **fields):
        self.s = self.p.change(
            action,
            dict(project=self.s["project"], version=self.s["version"], **fields),
            raw,
        )

    def ready(self):
        with patch.object(jobs, "import_room", return_value=ROOM):
            self.change("upload", jobs.SAMPLE.read_bytes())
        self.change("select", camera="Interior")

    def deny(self, action, **fields):
        with self.assertRaises(jobs.Denied):
            self.change(action, **fields)
        self.assertEqual(self.p.state(), self.s)

    def test_reject_unknown_before_parser(self):
        with patch.object(jobs, "execute") as launch:
            self.deny("upload", raw=jobs.SAMPLE.read_bytes()[:-1])
            self.change("upload", (jobs.LAB / "stage1/blocked.fbx").read_bytes())
            self.assertEqual(self.s["phase"], "BLOCKED")
            self.deny("select", camera="Interior")
            self.deny("render")
            launch.assert_not_called()

    def test_mismatched_candidate_rolls_back(self):
        with patch.object(jobs, "import_room", return_value=dict(ROOM, cameras=[])):
            self.deny("upload", raw=jobs.SAMPLE.read_bytes())
        self.assertEqual(
            self.p.db.execute("select count(*) from blobs").fetchone(), (0,)
        )

    def test_plan_boundary(self):
        self.ready()
        for prompt in ("move wall", "sage and move camera", "clay blue"):
            self.change("propose", prompt=prompt)
            self.assertIsNone(self.s["proposal"])
            self.assertEqual(self.s["phase"], "READY")
        for prompt in ([], None, "", "x" * 257):
            self.deny("propose", prompt=prompt)
        self.deny("propose", prompt="blue", target="Floor")
        self.deny("select", camera="fallback")
        self.deny("approve", id="manual")
        self.deny("render")

    def test_faulty_planner_is_not_authority(self):
        self.ready()
        with patch(
            "prototype.dialogue.respond",
            return_value=dict(
                kind="propose", text="test", target="Floor", color="#668676"
            ),
        ):
            self.deny("propose", prompt="sage")

    def test_explicit_approval_and_rollback(self):
        self.ready()
        before = self.s
        self.change("propose", prompt="make Accent clay")
        plan = self.s["proposal"]
        self.assertEqual(self.s["scene"], ROOM)
        self.deny("approve", id="stale")
        self.deny("render")
        for field, value in (
            ("baseline", "other"),
            ("target", "Floor"),
            ("camera", "fake"),
            ("project", "x"),
            ("operation", "move"),
            ("color", "#ffffff"),
        ):
            body = dict(plan, **{field: value})
            del body["id"]
            with self.assertRaises(jobs.Denied):
                approval.validate(
                    context(before),
                    dict(body, id=jobs.digest(body)),
                    "make Accent clay",
                    plan["issued"],
                )
        self.change("approve", id=plan["id"])
        self.assertEqual(protected(self.s["scene"]), protected(ROOM))
        self.assertNotEqual(self.s["scene"], ROOM)
        self.deny("approve", id=plan["id"])
        with patch.object(jobs, "still", side_effect=jobs.Denied("WORKER_BLOCKED")):
            self.deny("render")
        self.change("rollback")
        self.assertEqual(self.s["scene"], ROOM)
        self.assertEqual(self.s["baseline"], before["baseline"])
        self.deny("render")

    def test_stale_reject_and_restart(self):
        self.ready()
        self.change("propose", prompt="Accent blue")
        old = self.s["proposal"]["id"]
        self.change("reject", id=old)
        self.change("propose", prompt="Accent blue")
        self.deny("approve", id=old)
        other = Project(self.path)
        self.addCleanup(other.db.close)
        self.assertEqual(other.state(), self.s)
        old = self.s
        self.change("reset")
        self.assertNotEqual(old["project"], self.s["project"])
        with self.assertRaises(jobs.Denied):
            other.change("reset", dict(project=old["project"], version=0))
        for v in (True, False, -1, 1, 0.0):
            with self.assertRaises(jobs.Denied):
                other.change("reset", dict(project=self.s["project"], version=v))

    def test_immutable_records(self):
        self.ready()
        for table in ("history", "blobs"):
            for query in (f"delete from {table}", f"update {table} set id='x'"):
                with self.assertRaises(sqlite3.IntegrityError):
                    with self.p.db:
                        self.p.db.execute(query)
        self.assertEqual(self.p.state(), self.s)

    def test_missing_inconclusive_and_spliced_results(self):
        png = b"\x89PNG\r\n\x1a\n"
        checks = dict(camera=True, appearance=True, geometry=True, png=jobs.sha(png))
        for k, v in [
            ("camera", None),
            ("appearance", False),
            ("geometry", 1),
            ("png", "wrong"),
        ]:
            with self.assertRaises(jobs.Denied):
                jobs.validate_checks(png, dict(checks, **{k: v}))
