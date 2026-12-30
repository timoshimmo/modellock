import unittest
from harness.r11.reuse import trial as t


class Reuse(unittest.TestCase):
    def test_cold_matches(self):
        record = t.base.read(t.HERE / "evidence.json")
        self.assertEqual(record["worker"], t.base.digest(t.worker().encode()))
        self.assertEqual(record["delivery"], "BLOCKED")
        baseline = t.base.read(t.base.HERE / "evidence.json")["views"]
        for view, row in zip(t.ROUTE, record["runs"], strict=True):
            self.assertEqual(row["view"], view)
            self.assertEqual(row["job"], t.key(t.scene(view)))
            prior = baseline[view][t.ENGINE]
            self.assertEqual(row["capture"], t.key(prior["capture"]))
            self.assertEqual(row["cold_match"], prior["rgb16"] == row["rgb16"])
        self.assertEqual(record["runs"][0], record["runs"][2])

    def test_invalidation(self):
        jobs = [t.scene(v) for v in t.ROUTE]
        t.validate(jobs)
        baseline = t.shared(jobs[0])
        self.assertNotEqual(baseline, t.shared(jobs[0], "new"))
        for change in (
            dict(samples=32),
            dict(resolution=[320, 180]),
            dict(objects={}),
            dict(extras=[]),
            dict(watts=0),
        ):
            with self.assertRaises(ValueError):
                t.validate([jobs[0], jobs[1] | change, jobs[2]])
        with self.assertRaises(ValueError):
            t.shared(t.scene("FX02"))

    def test_stale_camera(self):
        a = t.scene("FX04A")
        b = t.scene("FX04B")
        self.assertEqual(t.shared(a), t.shared(b))
        with self.assertRaises(ValueError):
            t.validate([a, b | {"eye": a["eye"]}, a])
        with self.assertRaises(ValueError):
            t.validate([a, a, a])
