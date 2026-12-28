from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

if __package__:
    from . import trial
else:
    import trial


class PrivateReceipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = trial.load()
        cls.report = trial.simulate(cls.entries)

    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.db = Path(work.name) / "test.sqlite"
        self.job = self.entries["cycles-finish"]
        trial.initialize(self.db, self.job[0])

    def test_checked_in_exr_evidence(self):
        saved = json.loads((trial.HERE / "evidence.json").read_bytes())
        self.assertEqual(
            saved["implementation"], trial.sha(Path(trial.__file__).read_bytes())
        )
        self.assertEqual(
            saved["source"], trial.sha((trial.BRIDGE / "results.json").read_bytes())
        )
        self.assertEqual(saved["artifact"], "raw.exr")
        self.assertEqual(
            saved["staged"],
            {k: r[0]["files"]["raw.exr"] for k, r in self.entries.items()},
        )
        self.assertEqual(saved["trials"], json.loads(json.dumps(self.report)))

    def test_controls(self):
        for name, row in self.report.items():
            self.assertEqual(row["delivery"], "BLOCKED")
            self.assertEqual(
                row["current"], name in ("cycles-plain", "cycles-finish", "supersede")
            )
            self.assertEqual(row["receipts"], int(row["current"] or name == "rollback"))
        self.assertEqual(
            self.report["supersede"]["outcomes"], ["fenced", "local-only", "duplicate"]
        )
        for key in (
            "cycles-shift",
            "cycles-lens",
            "mitsuba-plain",
            "mitsuba-finish",
            "substitution",
        ):
            self.assertEqual(self.report[key]["outcomes"], ["inconclusive"] * 2)

    def test_recovery(self):
        self.assertEqual(
            self.report["crash"]["outcomes"],
            ["exit-72-uncommitted", "fenced", "fenced"],
        )
        self.assertEqual(self.report["restart"]["outcomes"], ["fenced", "fenced"])
        self.assertEqual(self.report["drift"]["outcomes"], ["artifact-drift"] * 2)
        self.assertEqual(self.report["revoke"]["outcomes"], ["inactive"] * 2)
        self.assertEqual(
            self.report["rollback"]["outcomes"], ["local-only", "inactive", "inactive"]
        )

    def test_revoke_then_restart(self):
        old = trial.stage(self.db, self.job)
        trial.change(self.db, "revoke")
        trial.change(self.db, "restart")
        self.assertEqual(trial.receive(self.db, old, 1), "inactive")
        with self.assertRaises(ValueError):
            trial.stage(self.db, self.job)

    def test_lease_clock(self):
        old = trial.stage(self.db, self.job)
        self.assertEqual(trial.receive(self.db, old, 10), "expired")
        self.assertEqual(trial.receive(self.db, old, 9), "clock-invalid")
        self.assertEqual(trial.receive(self.db, old, 11), "expired")
        fresh = trial.stage(self.db, self.job, expiry=15)
        self.assertEqual(trial.receive(self.db, fresh, 14), "local-only")

    def test_simultaneous_responses(self):
        response = trial.stage(self.db, self.job)
        with ThreadPoolExecutor(max_workers=4) as pool:
            outcomes = list(
                pool.map(lambda _: trial.receive(self.db, response, 1), range(4))
            )
        self.assertCountEqual(
            outcomes, ["local-only", "duplicate", "duplicate", "duplicate"]
        )
        self.assertEqual(trial.inspect(self.db)["receipts"], 1)

    def test_rollback_fences_old_lease(self):
        old = trial.stage(self.db, self.job)
        trial.change(self.db, "rollback")
        self.assertEqual(trial.receive(self.db, old, 2), "inactive")
        self.assertEqual(trial.inspect(self.db)["receipts"], 0)
        with self.assertRaises(ValueError):
            trial.stage(self.db, self.job)

    def test_inactive_request_scope(self):
        with self.assertRaises(ValueError):
            trial.stage(self.db, self.entries["cycles-plain"])

    def test_substitution_before_stage(self):
        req, reply, data = self.job
        _, other, wrong_data = self.entries["cycles-plain"]
        for submitted, wrong in [
            (reply, wrong_data),
            (other, data),
            (dict(reply, binding=""), data),
        ]:
            with self.assertRaises(ValueError):
                trial.stage(self.db, (req, submitted, wrong))
        self.assertEqual(trial.inspect(self.db)["history"], [])
        for key in ("wrong_bytes", "wrong_reply", "false_match"):
            self.assertEqual(self.report[key]["history"], [])
            self.assertEqual(
                self.report[key]["outcomes"],
                [
                    "wrong staged artifact"
                    if key == "wrong_bytes"
                    else "wrong staged reply"
                ],
            )

    def test_exr_rejects_capture(self):
        path = self.db.with_name("exr.sqlite")
        trial.initialize(path, self.job[0], "raw.exr")
        with self.assertRaisesRegex(ValueError, "wrong staged artifact"):
            trial.stage(path, self.job)

    def test_changed_request_rejected_at_initialization(self):
        req = dict(self.job[0], approval="not-in-packet")
        with self.assertRaisesRegex(ValueError, "unknown R1 scope"):
            trial.initialize(self.db.with_name("invalid.sqlite"), req)

    def test_forged_verdict_against_pinned_scope(self):
        req, reply, data = self.entries["cycles-lens"]
        path = self.db.with_name("reject.sqlite")
        trial.initialize(path, req)
        with self.assertRaisesRegex(ValueError, "wrong staged reply"):
            trial.stage(path, (req, dict(reply, camera="MATCH"), data))
        self.assertEqual(trial.inspect(path)["receipts"], 0)
