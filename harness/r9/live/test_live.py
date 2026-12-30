import json
import unittest
from copy import deepcopy
from harness.r9.live import replay as r


class Boundaries(unittest.TestCase):
    def setUp(self):
        self.record = json.loads((r.HERE / "evidence.json").read_bytes())

    def test_anchors(self):
        for engine, (_, _, anchor) in r.ADAPTERS.items():
            script = r.instrument(engine)
            self.assertEqual(script.count('_inspect("before")'), 1)
            self.assertEqual(script.count('_inspect("after")'), 1)
            self.assertLess(script.index('_inspect("before")'), script.index(anchor))
            self.assertLess(
                script.index("before != capture()"), script.index('_inspect("after")')
            )

    def test_frozen_observations(self):
        r.validate(self.record)

    def test_reject_splices(self):
        for key in r.ADAPTERS:
            for mutation in (
                "swap",
                "missing",
                "frame",
                "camera",
                "samples",
                "delivery",
            ):
                data = deepcopy(self.record)
                row = data["engines"][key]
                obs = row["observations"]
                if mutation == "swap":
                    obs.reverse()
                elif mutation == "missing":
                    obs.pop()
                elif mutation == "frame":
                    row["rgb16"].reverse()
                elif mutation == "camera":
                    row["capture"]["fov"] = 0
                elif mutation == "samples":
                    obs[0]["samples"] = 192
                else:
                    data["delivery"] = "ALLOWED"
                with (
                    self.subTest(engine=key, mutation=mutation),
                    self.assertRaises(ValueError),
                ):
                    r.validate(data)

    def test_reject_transient_drift(self):
        for engine in r.ADAPTERS:
            runtime = r.probe.expected(engine)
            records = [
                dict(seed=seed, phase=phase, samples=24, runtime=deepcopy(runtime))
                for seed in [101, 202]
                for phase in ["before", "after"]
            ]
            r.summarize(engine, records)
            for key in ["materials", "lights"]:
                bad = deepcopy(records)
                bad[1]["runtime"][key].clear()
                with self.assertRaises(ValueError):
                    r.summarize(engine, bad)
