from copy import deepcopy
import json
from unittest import TestCase

from trial import build, check, digest, framing, HERE


class Render(TestCase):
    def setUp(self):
        self.bounds, self.job = build()
        self.report = json.loads((HERE / "evidence.json").read_bytes())

    def test_baseline(self):
        self.assertEqual(len(self.bounds), 12)
        self.assertEqual(self.report["bounds"], self.bounds)
        self.assertEqual(self.report["job"], digest(self.job))
        self.assertEqual(
            sum(len(m["faces"]) for m in self.job["objects"].values()), 144
        )
        self.assertEqual(
            self.report["projected_rear_and_benches"], framing(self.bounds)
        )
        self.assertEqual(self.report["delivery"], "BLOCKED")

    def test_crop(self):
        self.bounds["unit0.arm"][0][0] = -10
        with self.assertRaises(ValueError):
            framing(self.bounds)

    def test_readback(self):
        for engine, result in self.report["engines"].items():
            self.assertEqual(result["objects"], digest(self.job["objects"]))
            captured = dict(
                objects=self.job["objects"],
                view="Primary",
                **{k: result[k] for k in ("version", "clip", "world", "fov")},
            )
            self.assertEqual(
                check(self.job, engine, captured)["objects"], result["objects"]
            )
            for path, value in [
                (["world", 0, 3], 3.1),
                (["clip", 0], 0.101),
                (["fov"], 1.8),
                (["view"], "Other"),
                (["objects", "chart", "uv", 0, 0], 1),
                (["objects", "unit0_arm", "material"], "oak"),
                (["objects", "lid", "vertices", 0, 2], 3.1),
                (["objects", "deck", "faces", 0, 1], 0),
            ]:
                changed = deepcopy(captured)
                target = changed
                for key in path[:-1]:
                    target = target[key]
                target[path[-1]] = value
                with self.assertRaises(ValueError):
                    check(self.job, engine, changed)
