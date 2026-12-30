import json
import unittest
from copy import deepcopy
from trial import HASHES, HERE, candidate, check, inputs


class Pair(unittest.TestCase):
    def setUp(self):
        self.source, self.fbx = inputs()
        self.job = candidate(self.source, self.fbx)
        self.report = json.loads((HERE / "evidence.json").read_bytes())

    def test_frozen(self):
        self.assertEqual(self.report["inputs"], HASHES)
        self.assertEqual(self.report["delivery"], "BLOCKED")
        self.assertEqual(self.report["approval"], "PENDING")
        self.assertEqual(set(self.report["engines"]), {"cycles", "mitsuba"})
        for engine, row in self.report["engines"].items():
            check(engine, self.job, row["authoredCoat"]["capture"])
            check(
                engine,
                dict(self.job, materials=self.fbx["observed_materials"]),
                row["importedCoat"]["capture"],
            )
            self.assertGreater(row["coatChangedPixels"], 0)
            self.assertNotEqual(
                row["authoredCoat"]["rgb16"], row["importedCoat"]["rgb16"]
            )

    def test_binding(self):
        for name in ["Primary", "Alternate"]:
            d = deepcopy(self.fbx)
            d["observed_views"][name]["id"] = "R4-FX02-" + (
                "Alternate" if name == "Primary" else "Primary"
            )
            with self.assertRaises(ValueError):
                candidate(self.source, d)
        self.fbx["mapping"]["applied"] = True
        with self.assertRaises(ValueError):
            candidate(self.source, self.fbx)

    def test_challenges(self):
        for engine, row in self.report["engines"].items():
            for path, value in [
                (["id"], "R4-FX02-Alternate"),
                (["clip", 0], 0.25),
                (["world", 2, 3], 4),
                (["objects", "Deck", "vertices", 0, 0], 22),
                (["objects", "Screen", "faces", 0], [1, 1, 1]),
                (["objects", "Deck", "coat"], False),
                (["objects", "Deck", "coat"], 0.0),
                (["objects", "Screen", "material"], "Stone"),
                (["objects", "Screen", "metallic"], 0.0),
                (["objects", "Deck", "roughness"], 0.0),
                (["objects", "Screen", "rgb", 0], 0.0),
                (["lens" if engine == "cycles" else "horizontal_fov"], 37.5),
                (["objects", "Deck"], None),
            ]:
                with self.subTest(engine=engine, path=path):
                    data = deepcopy(row["authoredCoat"]["capture"])
                    target = data
                    for key in path[:-1]:
                        target = target[key]
                    target[path[-1]] = value
                    with self.assertRaises(ValueError):
                        check(engine, self.job, data)
