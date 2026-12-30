import json
import math
import unittest

import numpy as np

from harness.r9.light import trial as t


class Light(unittest.TestCase):
    def test_quadrature(self):
        c = t.config()
        for distance in c["distances"]:
            for width in (c["width"], c["width"] / 2):
                x = ((np.arange(400) + 0.5) / 400 - 0.5) * width
                irradiance = (
                    distance / (x[None, :] ** 2 + x[:, None] ** 2 + distance**2) ** 1.5
                ).mean()
                expected = (
                    irradiance
                    * np.array(c["rgb"])
                    * c["watts"]
                    * c["rho"]
                    / (4 * math.pi**2)
                )
                np.testing.assert_allclose(
                    t.reference(distance, width), expected, rtol=1e-6
                )

    def test_invalid_inputs(self):
        for bad in [0, -1, float("inf"), float("nan")]:
            with self.assertRaises(ValueError):
                t.reference(bad, 0.5)
            with self.assertRaises(ValueError):
                t.reference(1, bad)
            frame = np.ones((32, 32, 3), dtype=np.float32)
            frame[0, 0, 0] = bad
            with self.assertRaises(ValueError):
                t.measure(frame, 1)

    def test_evidence(self):
        record = json.loads((t.HERE / "evidence.json").read_bytes())
        self.assertEqual(record["config"], t.config())
        self.assertEqual(record["delivery"], "BLOCKED")
        self.assertEqual(set(record["engines"]), set(t.VERSIONS))
        for name, entry in record["engines"].items():
            self.assertEqual(entry["version"], t.VERSIONS[name])
            frames = entry["frames"]
            self.assertNotEqual(frames["1"]["sha256"], frames["2"]["sha256"])
            for d in (1, 2):
                for area, width in (("central", 0.25), ("full", 0.5)):
                    row = frames[str(d)]["regions"][area]
                    expected = t.reference(d, width)
                    np.testing.assert_array_equal(row["predicted"], expected)
                    measured = np.asarray(row["measured"])
                    self.assertTrue(
                        np.isfinite(measured).all() and (measured > 0).all()
                    )
                    np.testing.assert_array_equal(
                        row["relative_error"], measured / expected - 1
                    )
                    if d == 1:
                        self.assertTrue(
                            np.all(
                                measured
                                > np.asarray(frames["2"]["regions"][area]["measured"])
                            )
                        )
