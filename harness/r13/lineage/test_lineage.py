import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image

from harness.r13.lineage import report as r


class Lineage(unittest.TestCase):
    def setUp(self):
        self.origin = r.base.read(r.base.HERE / "evidence.json")["views"]["FX04A"][
            "cycles"
        ]
        self.frame, self.crop, self.repeat = map(
            r.records, (r.full.HERE, r.region.HERE, r.REPEAT)
        )

    def link(self):
        return r.link("cycles", self.origin, self.frame, self.crop, self.repeat)

    def test_rebuild(self):
        saved = r.base.read(Path(__file__).with_name("evidence.json"))
        self.assertEqual(self.link(), saved["engines"]["cycles"])

    def test_shifted_camera(self):
        job = r.full.job()
        job["eye"][0] += 0.01
        with (
            patch.object(r.full, "job", return_value=job),
            self.assertRaisesRegex(ValueError, "camera/job"),
        ):
            self.link()

    def test_spliced_capture(self):
        targets = self.crop[0]["engines"]
        targets["cycles"]["capture"] = targets["mitsuba"]["capture"]
        with self.assertRaisesRegex(ValueError, "capture"):
            self.link()

    def test_spliced_usage(self):
        self.frame[1]["cycles"] = self.frame[1]["mitsuba"]
        with self.assertRaisesRegex(ValueError, "usage"):
            self.link()

    def test_reused_holdout(self):
        self.repeat[0]["engines"]["cycles"]["rgb16"] = self.crop[0]["engines"][
            "cycles"
        ]["rgb16"]
        with self.assertRaisesRegex(ValueError, "target"):
            self.link()

    def test_relabelled_seed(self):
        self.repeat[0]["job"] = self.crop[0]["job"]
        with self.assertRaisesRegex(ValueError, "region job"):
            self.link()

    def test_relabelled_delivery(self):
        self.frame[0]["delivery"] = "PASS"
        with self.assertRaisesRegex(ValueError, "scope"):
            self.link()

    def test_replaced_pixel_with_matching_file_digest(self):
        path = r.region.HERE / "pair.png"
        pixels = np.array(Image.open(path))
        pixels[1, 2, 0] ^= 1
        with self.assertRaises(ValueError):
            r.check_png(path, self.crop[0]["plate"], pixels)

    def test_replaced_manifest(self):
        with (
            patch.object(r, "PIN", "0" * 64),
            self.assertRaisesRegex(ValueError, "evidence.sha256"),
        ):
            r.archives()

    def test_substituted_region(self):
        digest = self.link()["region_812"]["rgb16"]
        with self.assertRaises(ValueError):
            r.pinned(r.REPEAT / "cycles.rgb16", digest)

    def test_missing_and_symlink(self):
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "cycles.rgb16"
            digest = self.link()["region_812"]["rgb16"]
            with self.assertRaises(ValueError):
                r.pinned(path, digest)
            path.symlink_to(r.region.HERE / path.name)
            with self.assertRaises(ValueError):
                r.pinned(path, digest)
