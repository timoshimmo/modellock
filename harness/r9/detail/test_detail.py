import unittest
import numpy as np
from harness.r9.detail import report as r
from harness.r9.detail.guides import cast


class Detail(unittest.TestCase):
    def test_guides(self):
        ids, a, n = cast(r.reference(), 0.5, 0.5)
        self.assertEqual(ids[96, 144], "rear")
        np.testing.assert_array_equal(n[96, 144], [0, -1, 0])
        self.assertTrue(np.allclose(np.linalg.norm(n, axis=-1), 1))
        self.assertTrue(np.all((a >= 0) & (a <= 1)))
        self.assertEqual(ids[190, 144], "deck")
        np.testing.assert_array_equal(n[190, 144], [0, 0, 1])
        # Near the upper left of the chart, the first two cells differ by a blue step.
        np.testing.assert_array_equal(a[45, 55], [0, 0, 0])
        self.assertEqual(a[45, 85, 2], 1)

    def test_references(self):
        job = r.reference()
        self.assertEqual(job["seeds"], [303, 404])
        self.assertTrue(set(job["seeds"]).isdisjoint([101, 202]))
        report = r.read(r.HERE / "evidence.json")
        self.assertEqual(report["edge_pixels"], 2244)
        self.assertEqual(report["approval"], "PENDING")
        for engine, row in report["engines"].items():
            self.assertEqual(len(set(row["rgb16"])), 2)
            for name in ["r8", "raw", "guided", "ensemble"]:
                self.assertEqual(len(row[name]["individual"]), 2)
                self.assertTrue(
                    all(np.isfinite(v) and v > 0 for v in row[name]["pair"].values())
                )

    def test_invalid_measurements(self):
        x = np.zeros(r.SHAPE, dtype=np.uint8)
        mask = np.zeros(r.SHAPE[:2], bool)
        with self.assertRaises(ValueError):
            r.errors(x, x, mask)
        mask[0, 0] = True
        y = x.copy()
        y[0, 0] = 255
        delta = r.errors(x, y, mask)
        self.assertEqual(delta["boundary_mae"], 255)
        self.assertAlmostEqual(delta["mae"], 255 / (192 * 288))

    def test_frozen_repeat(self):
        initial = r.read(r.HERE / "evidence.json")
        repeat = r.read(r.HERE / "repeat/evidence.json")
        for engine, row in repeat["engines"].items():
            first = initial["engines"][engine]
            self.assertEqual(len(set(first["rgb16"] + row["rgb16"])), 4)
            for key in ("png", "ensemble_png"):
                self.assertEqual(row[key], first[key])
            for result in (first, row):
                for metric in ("mae", "boundary_mae"):
                    self.assertLess(
                        result["ensemble"]["pair"][metric], result["r8"]["pair"][metric]
                    )
                    self.assertLess(
                        result["r8"]["pair"][metric], result["guided"]["pair"][metric]
                    )

    def test_orientation_reversal(self):
        rgb = np.arange(3 * 7 * 9).reshape(7, 9, 3)
        np.testing.assert_array_equal(r.ensemble(rgb, lambda a: a), rgb)

    def test_invalid_inputs(self):
        for value in (0, -1, np.nan, np.inf):
            with self.assertRaises(ValueError):
                r.validate(np.full(r.SHAPE, value, dtype="<f2"))
        x = np.ones(r.SHAPE)
        for guide in (x * 2, x * np.nan, x[:1]):
            with self.assertRaises(ValueError):
                r.guided(x, x, guide)
