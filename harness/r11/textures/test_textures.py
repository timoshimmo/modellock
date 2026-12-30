from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
import numpy as np
from harness.r11.textures import trial as t


class Residency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((t.HERE / "evidence.json").read_bytes())

    def test_generated_sources_and_denials(self):
        with TemporaryDirectory() as root:
            folder = Path(root)
            rows = t.build(folder)
            self.assertEqual(rows, self.report["assets"])
            t.check(folder, rows)
            with self.assertRaises(ValueError):
                t.check(folder, rows[:3])
            with self.assertRaises(ValueError):
                t.check(folder, rows[:3] + [rows[0]])
            source = folder / "3.png"
            source.rename(folder / "missing.png")
            with self.assertRaises(ValueError):
                t.check(folder, rows)
            source.write_bytes((folder / "1.png").read_bytes())
            with self.assertRaises(ValueError):
                t.check(folder, rows)
            source.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                t.check(folder, rows)

    def test_invalid_frames(self):
        data = np.zeros((128, 128, 3), dtype=np.float32)
        for bad in [data[0], data.astype(float), data + np.nan]:
            with self.assertRaises(ValueError):
                t.measure(bad)

    def test_registration(self):
        data = np.zeros((128, 128, 3), np.float32)
        self.assertEqual(t.measure(data)["changed_pixels"], 128 * 128)

    def test_readbacks(self):
        self.assertEqual(self.report["delivery"], "BLOCKED")
        self.assertEqual(self.report["config"], t.CFG)
        usage = json.loads((t.HERE / "usage.json").read_bytes())
        for engine, version in t.VERSIONS.items():
            observation = self.report["engines"][engine]
            self.assertEqual(
                observation["decoded"], [r["decoded"] for r in self.report["assets"]]
            )
            self.assertEqual(observation["version"], version)
            self.assertEqual(observation["frame"]["changed_pixels"], 0)
            self.assertLess(observation["frame"]["max_code_error"], 0.5)
            self.assertGreater(usage[engine]["peak_rss_kib"], 0)
            self.assertGreater(usage[engine]["seconds"], 0)
