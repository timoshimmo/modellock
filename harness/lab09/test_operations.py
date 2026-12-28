import unittest
from decimal import Decimal

if __package__:
    from .operations import Pool, estimate, report, simulate
else:
    from operations import Pool, estimate, report, simulate


class Operations(unittest.TestCase):
    def test_admission(self):
        p = Pool()
        with self.assertRaises(ValueError):
            p.submit("x", memory=9)
        self.assertFalse(p.jobs)
        p.submit("x", memory=8)
        with self.assertRaises(ValueError):
            p.submit("x", "changed")
        with self.assertRaises(ValueError):
            p.step("x", 1, "commit", proof=True, profile="preview-v1")
        self.assertEqual(p.ledger, [["x", "reserve"]])

    def test_pressure(self):
        r = simulate()["back_pressure"]
        self.assertEqual(r["events"], [["b", 1, "capacity wait"]])
        self.assertEqual(r["jobs"]["b"]["attempts"][0]["states"],
                         ["QUEUED", "PREPARING", "CANCELLED"])

    def test_cancel(self):
        for state, sec in (("QUEUED", 0), ("PREPARING", 0), ("RENDERING", 3), ("VERIFYING", 8)):
            r = simulate()["cancel_" + state]
            a, = r["jobs"]["a"]["attempts"]
            self.assertEqual(a["states"][-2:], [state, "CANCELLED"])
            self.assertEqual(a["gpu_seconds"], sec)
            self.assertEqual(r["mock_ledger"], [["a", "reserve"], ["a", "release"]])
            self.assertFalse(r["synthetic_outputs"])

    def test_fence_and_repeated_event(self):
        r = simulate()["retry"]
        first, second = r["jobs"]["a"]["attempts"]
        self.assertEqual(first["states"][-1], "FAILED")
        self.assertEqual(second["previous"], first["fence"])
        self.assertEqual(first["gpu_seconds"] + second["gpu_seconds"], 11)
        self.assertEqual(r["synthetic_outputs"], {"a": 2})
        self.assertEqual(r["mock_ledger"], [["a", "reserve"], ["a", "settle"]])
        self.assertEqual([x[1] for x in r["events"]], [1, 2])

    def test_no_unsafe_publication(self):
        for case in ("retry_exhausted", "scene failure", "profile mismatch", "missing proof"):
            r = simulate()[case]
            attempts = r["jobs"]["a"]["attempts"]
            self.assertEqual(len(attempts), 2 if case == "retry_exhausted" else 1)
            self.assertEqual(attempts[-1]["reason"], "lost" if len(attempts) == 2 else case)
            self.assertFalse(r["synthetic_outputs"])
            self.assertEqual(r["mock_ledger"][-1][1], "release")

    def test_guard(self):
        for telemetry, cap in [(True, 10), (False, 100)]:
            p = Pool()
            p.guard(4, 3, 2, 1, cap, telemetry)
            with self.assertRaises(ValueError):
                p.submit("blocked")
            r = simulate()[p.alert]
            self.assertEqual(r["events"][0][0], "alert")
            self.assertFalse(r["synthetic_outputs"])

    def test_worksheet(self):
        for r in report()["scenarios"]:
            self.assertEqual(sum(r["components_usd"].values()), r["total_usd"])
            self.assertEqual(r["unit_usd"] is None, r["accepted"] == 0)
        self.assertEqual(estimate("preview", 80, 10)["billed_seconds"], 1650)
        self.assertEqual(estimate("final", 80, 10)["billed_seconds"], 24750)
        self.assertEqual(estimate("final", 80, 10)["components_usd"]["host_retries"], Decimal("1"))
        self.assertEqual(estimate("preview", 100, 0, jobs=1)["billed_seconds"], 60)
        self.assertGreater(estimate("final", 80, 10, rejected=100)["total_usd"], 0)

    def test_sensitivity(self):
        for p in ("preview", "final"):
            base = estimate(p, 80, 10)["unit_usd"]
            self.assertGreater(estimate(p, 40, 10)["unit_usd"], base)
            self.assertGreater(estimate(p, 80, 30)["unit_usd"], base)
            self.assertGreater(estimate(p, 80, 10, rejected=10)["unit_usd"], base)
