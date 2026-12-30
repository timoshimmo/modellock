import json
import unittest
import numpy as np

from harness.r10.glass import trial as g


class Dielectric(unittest.TestCase):
    def test_exact_reference(self):
        np.testing.assert_allclose(g.reference(1.5), [1 / 13, 0, 12 / 13])
        np.testing.assert_allclose(g.reference(2.0), [1 / 5, 0, 4 / 5])
        for invalid in (True, 0, 1, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                g.reference(invalid)

    def test_denials(self):
        sample = np.full((32, 32, 3), [0.2, 0, 0.8], dtype=np.float32)
        g.measure(sample, 2.0, True)
        for invalid in (
            sample[:1],
            sample.astype(float),
            -sample,
            sample * np.nan,
            sample + 1,
        ):
            with self.assertRaises(ValueError):
                g.measure(invalid, 2.0, True)
        with self.assertRaises(ValueError):
            g.measure(sample, 2.0, False)
        sample[:, :, 0] = 0
        g.measure(sample, 2.0, False)
        with self.assertRaises(ValueError):
            g.measure(sample, 2.0, True)

    def test_evidence(self):
        record = json.loads((g.HERE / "evidence.json").read_bytes())
        self.assertEqual(record["delivery"], "BLOCKED")
        self.assertEqual(record["config"], g.config())
        self.assertEqual(set(record["engines"]), set(g.VERSIONS))
        digests = set()
        for engine, result in record["engines"].items():
            self.assertEqual(result["version"], g.VERSIONS[engine])
            frames = result["frames"]
            self.assertEqual(set(frames), set(g.config()["cases"]))
            for case, (ior, top) in g.config()["cases"].items():
                observation = frames[case]
                digests.add(observation["sha256"])
                prediction = g.reference(ior)
                if not top:
                    prediction[0] = 0
                self.assertEqual(observation["predicted"], prediction.tolist())
                measured = np.array(observation["measured"])
                self.assertTrue(np.isfinite(measured).all())
                self.assertEqual(
                    observation["residual"], (measured - prediction).tolist()
                )
                self.assertEqual(
                    observation["sum_error"], float(measured.sum() - prediction.sum())
                )
                self.assertEqual(measured[1], 0)
            low, high, dark = [
                frames[c]["measured"] for c in ("1.5", "2.0", "unlit_top")
            ]
            self.assertTrue(dark[0] == 0 < low[0] < high[0])
            self.assertTrue(0 < high[2] < low[2])
            self.assertEqual(dark[2], low[2])
        self.assertEqual(len(digests), 6)
