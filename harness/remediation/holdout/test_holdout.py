"""Post-freeze challenges on two existing synthetic snapshots."""

from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import unittest

from harness.remediation.precision import replay


ROOT = Path(__file__).resolve().parents[2]
PINS = {
    "remediation/precision/replay.py": "98bae258311eaebaccd78801c91e9ca7073d977491a7fa54fa4053941d5d0e61",
    "lab08/assurance.py": "5141b7f8806d29470cafda534618dfbf3caca4ab0684bf0fd98c1a5077573e50",
    "lab07/scene.json": "b2a7e8de072425f2b55ceaea14bea63deb1de482efd81e5fd1653b70c7862c30",
    "lab07/ifc.json": "1dc1854af1ca1bbb293c9be550cfb4bd82b249fd71eb2c6723e43b2d59c4c00a",
}


class WithheldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for name, pin in PINS.items():
            if sha256((ROOT / name).read_bytes()).hexdigest() != pin:
                raise ValueError("Review the changed input before rerun: " + name)

    def check(self, fixture, mutate, dimension, label, old):
        base = json.loads((ROOT / "lab07" / (fixture + ".json")).read_bytes())
        pin = replay.lab.digest(replay.lab.manifest(base))
        child = deepcopy(base)
        mutate(child["scene"])
        self.assertNotEqual(base, child)
        result = replay.compare(base, child, pinned=pin)
        self.assertEqual(result["delivery"], "BLOCKED")
        self.assertEqual(result["comparison"][dimension], label)
        self.assertEqual(result["old"][dimension], old)
        if fixture == "ifc":
            self.assertEqual(result["comparison"]["camera"], "BLOCKED")

    def test_inventory_order(self):
        for fixture in ("scene", "ifc"):
            with self.subTest(fixture=fixture):
                self.check(
                    fixture,
                    lambda s: s["objects"].reverse(),
                    "geometry",
                    "SAME",
                    "SAME",
                )

    def test_one_step_scale(self):
        for fixture, name in (("scene", "Right"), ("ifc", "Pendant")):
            with self.subTest(fixture=fixture):

                def shrink(scene):
                    (item,) = (o for o in scene["objects"] if o["name"] == name)
                    for key in ("local", "world"):
                        item[key][10] = math.nextafter(item[key][10], 0)

                self.check(fixture, shrink, "geometry", "CHANGED", "SAME")

    def test_ifc_diagonal(self):
        def flip(scene):
            faces = scene["meshes"][0]["faces"]
            self.assertEqual(faces[:2], [[1, 0, 3], [2, 1, 3]])
            # Same planar quad and winding. Replace edge 1–3 with 0–2.
            faces[:2] = [[1, 0, 2], [2, 0, 3]]

        self.check("ifc", flip, "geometry", "CHANGED", "CHANGED")

    def test_optics(self):
        for key in ("clip_start", "shift_x"):
            with self.subTest(key=key):

                def change(scene):
                    camera = scene["cameras"][0]
                    camera[key] = math.nextafter(camera[key], math.inf)

                self.check("scene", change, "camera", "CHANGED", "CHANGED")
