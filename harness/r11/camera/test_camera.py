import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from harness.r11.camera import replay as r


class CameraFrames(unittest.TestCase):
    def setUp(self):
        self.prior = r.baseline()["cases"]
        self.report = json.loads((r.HERE / "evidence.json").read_bytes())

    def test_recompute(self):
        self.assertEqual(r.summarize(r.HERE / "frames", self.prior), self.report)
        self.assertEqual(self.report["delivery"], "BLOCKED")

    def test_matches_are_insufficient(self):
        for case, row in self.report["frames"].items():
            self.assertEqual(row["staged"]["changed_labels"], 0)
            self.assertEqual(row["staged"]["rgb8"], row["source"]["rgb8"])
            self.assertEqual(
                row["staged"]["camera_changes"],
                ["active", "clip", "projection", "world"],
            )
            self.assertGreater(row["imported"]["changed_labels"], 0)
            self.assertIsNone(self.prior[case]["staged"]["active"])

    def test_raster_size(self):
        self.assertEqual(r.size(self.prior["shift"]["source"]), (180, 120))
        self.assertEqual(r.size(self.prior["crop"]["source"]), (108, 48))
        self.assertEqual(r.size(self.prior["crop"]["imported"]), (384, 216))

    def test_mutated_record(self):
        for k, value in [("active", "Primary"), ("border", 0), ("projection", [])]:
            prior = r.baseline()["cases"]
            prior["control"]["imported"][k] = value
            with self.assertRaises(ValueError):
                r.summarize(r.HERE / "frames", prior)

    def test_wrong_pixels(self):
        palette = {tuple(v) for v in self.report["labels"].values()}
        with TemporaryDirectory() as work:
            path = Path(work) / "test.png"
            for size, color in [
                ((108, 48), (85, 85, 85)),
                ((180, 120), (255, 0, 0)),
                ((180, 120), (85, 85, 85)),
            ]:
                image = Image.new("RGB", size, color)
                image.putpixel((0, 0), (85, 85, 85))
                image.save(path)
                with self.assertRaises(ValueError):
                    r.frame(path, self.prior["control"]["source"], palette)

    def test_receipts(self):
        receipts = json.loads((r.HERE / "receipts.json").read_bytes())
        self.assertEqual(
            set(receipts), {f"{c}.{e}" for c in r.CASES for e in ("blend", "fbx")}
        )
        for item in receipts.values():
            self.assertGreater(item["bytes"], 0)
            self.assertEqual(len(bytes.fromhex(item["sha256"])), 32)
