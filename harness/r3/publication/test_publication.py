"""R3 process and transaction regression. No live service."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from . import replay_publication as rp
else:
    import replay_publication as rp


class TrialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = rp.trial.load()
        cls.result = rp.replay()
        cls.cases = cls.result["trials"]

    def test_recorded_exr_and_capture_replay(self):
        saved = json.loads((rp.HERE / "evidence.json").read_bytes())
        self.assertEqual(saved["kind"], "raw.exr")
        self.assertEqual(saved["code"], self.result["code"])
        self.assertEqual(saved["trials"], self.cases)
        for case in ("cycles-finish", "cycles-lens", "cycles-plain"):
            self.assertEqual(
                saved["inputs"][case], self.entries[case][0]["files"]["raw.exr"]
            )

    def test_revoke_at_barrier_and_after_publish(self):
        self.assertEqual(
            self.cases["revoked"]["trace"], ["local-only", "revoked", "revoked"]
        )
        self.assertEqual(
            self.cases["revoke-after"]["trace"][-2:], ["private-read", "revoked"]
        )
        self.assertEqual(self.cases["rollback"]["read"], "revoked")
        self.assertEqual(self.cases["restart"]["read"], "fenced")
        self.assertEqual(
            self.cases["expired"]["trace"][1:3], ["expired", "clock-invalid"]
        )

    def test_supersession(self):
        self.assertEqual(
            self.cases["superseded"]["trace"],
            [
                "fenced",
                "fenced",
                "fenced",
                "local-only",
                "private-insert",
                "fenced",
                "duplicate",
            ],
        )

    def test_crash_boundaries(self):
        before = self.cases["before-commit"]["trace"]
        self.assertEqual(
            before[1:],
            [
                73,
                {"receipt": 1, "private_object": 0, "journal": 0},
                "absent",
                "fenced",
                "fenced",
            ],
        )
        after = self.cases["after-commit"]["trace"]
        self.assertEqual(
            after[1:],
            [
                74,
                {"receipt": 1, "private_object": 1, "journal": 1},
                "private-read",
                "duplicate",
                "duplicate",
            ],
        )

    def test_failures_and_counts(self):
        self.assertEqual(self.cases["drift"]["read"], "stage-drift")
        self.assertEqual(self.cases["lens"]["trace"][0], "inconclusive")
        self.assertEqual(self.cases["missing"]["read"], "missing-receipt")
        for name, row in self.cases.items():
            self.assertEqual(row["delivery"], "BLOCKED")
            visible = name in ("plain", "superseded", "after-commit")
            self.assertEqual(row["read"] == "private-read", visible)
            self.assertEqual(
                row["counts"]["receipt"], int(name not in ("missing", "lens"))
            )
            self.assertEqual(
                row["counts"]["private_object"], int(visible or name == "revoke-after")
            )
            self.assertEqual(row["counts"]["journal"], row["counts"]["private_object"])

    def issue(self, folder):
        path = Path(folder) / "gate.sqlite"
        rp.setup(path, self.entries["cycles-finish"][0], "capture.json")
        record = rp.invoke(path, "stage", raw=None, case="cycles-finish")
        self.assertEqual(rp.trial.receive(path, record["response"], 1), "local-only")
        return path, record["handle"]

    def test_cross_namespace_handle(self):
        with TemporaryDirectory() as folder, TemporaryDirectory() as second:
            _, other = self.issue(folder)
            path, active = self.issue(second)
            self.assertEqual(active[1], other[1])
            self.assertEqual(rp.invoke(path, "publish", handle=other, now=2), "fenced")
            self.assertEqual(rp.invoke(path, "read", handle=active, now=3), "absent")

    def test_parallel_publish_and_corruption(self):
        with TemporaryDirectory() as folder:
            path, handle = self.issue(folder)
            with ThreadPoolExecutor(max_workers=4) as pool:
                outcomes = list(
                    pool.map(
                        lambda _: rp.invoke(path, "publish", handle=handle, now=2),
                        range(4),
                    )
                )
            self.assertCountEqual(
                outcomes, ["private-insert", "duplicate", "duplicate", "duplicate"]
            )
            self.assertEqual(rp.audit(path)["private_object"], 1)
            with rp.trial.write(path) as db:
                db.execute("UPDATE private_object SET body=?", (b"altered",))
            self.assertEqual(
                rp.invoke(path, "read", handle=handle, now=3), "object-drift"
            )
            self.assertEqual(
                rp.invoke(path, "publish", handle=handle, now=4), "object-drift"
            )
