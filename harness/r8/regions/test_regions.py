import hashlib
import json
from pathlib import Path
from unittest import TestCase
import numpy as np
from project import inputs, labels, project, triangles


class Regions(TestCase):
    def test_labels(self):
        mask = labels()
        self.assertEqual(mask.shape, (192, 288))
        self.assertEqual(
            [mask[0, 144], mask[95, 144], mask[191, 144]], ["lid", "rear", "deck"]
        )
        self.assertEqual([mask[95, 0], mask[95, 287]], ["west", "east"])
        self.assertEqual((mask == "unresolved").sum(), 4)
        self.assertEqual(np.char.startswith(mask, "unit").sum(), 5464)
        saved = json.loads(Path(__file__).with_name("evidence.json").read_bytes())
        self.assertEqual(
            saved["mask_sha256"],
            hashlib.sha256(mask.astype("S16").tobytes()).hexdigest(),
        )

    def test_identity(self):
        for action in ("drop", "rename", "boolean", "winding", "swap"):
            d, m, b = inputs()
            if action == "drop":
                del m["unit1.arm"]
            elif action == "rename":
                m["alias"] = m.pop("deck")
            elif action == "boolean":
                m["deck"]["vertices"][0][0] = False
            elif action == "winding":
                m["deck"]["faces"][1].reverse()
            else:
                m["east"], m["west"] = m["west"], m["east"]
            with self.assertRaises(ValueError):
                project(d, m, b)

    def test_camera(self):
        for k, v in (
            ("active", 1),
            ("lens_mm", 15),
            ("near_mm", False),
            ("sensor_mm", [24, 36]),
            ("projection", "orthographic"),
        ):
            d, m, b = inputs()
            d["camera"]["Primary"][k] = v
            with self.assertRaises(ValueError):
                project(d, m, b)

    def test_clip_and_depth(self):
        wall = inputs()[1]["rear"]
        rays = np.array([[[0.0]], [[1.0]], [[0.0]]])
        eye = np.array([3.0, 0.65, 1.5])
        self.assertAlmostEqual(
            triangles(eye, rays, wall, (0.1, 10.0)).item(), 3.25, places=6
        )
        self.assertTrue(np.isinf(triangles(eye, rays, wall, (0.1, 3.2))).all())
