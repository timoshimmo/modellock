from pathlib import Path
import tempfile
import unittest

import numpy as np
import OpenEXR

from harness.r12.colour import exr


class Colour(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "test.exr"
        self.pixels, self.job, self.engine, self.spp = exr.fixture()

    def write(self):
        return exr.write(self.path, self.pixels, self.job, self.engine, self.spp)

    def verify(self):
        return exr.verify(self.path, self.pixels, self.job, self.engine, self.spp)

    def test_exact_half(self):
        report = self.write()
        self.assertEqual(report, self.verify())
        self.assertEqual(report["delivery"], "BLOCKED")
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        with self.assertRaises(FileExistsError):
            self.write()
        self.assertEqual(report, self.verify())

    def test_invalid_input(self):
        for pixels in (
            self.pixels[:2],
            self.pixels.astype(float),
            np.zeros_like(self.pixels),
            *[np.full_like(self.pixels, x) for x in (np.nan, np.inf, -1)],
        ):
            with self.assertRaises(ValueError):
                exr.write(self.path, pixels, self.job, self.engine, self.spp)
        for job, engine, spp in [
            (self.job, "cycles", 1),
            (self.job, "unknown", 1),
            ("A" * 64, self.engine, 1),
            (self.job, self.engine, True),
            (self.job, self.engine, 0),
        ]:
            with self.assertRaises(ValueError):
                exr.write(self.path, self.pixels, job, engine, spp)
        self.assertFalse(self.path.exists())

    def test_bad_metadata(self):
        for name, value in (
            ("modellockDelivery", "PASS"),
            ("modellockJobSHA256", "0" * 64),
            ("modellockWidth", 16),
            ("modellockSamples", 1.0),
            ("modellockColour", "sRGB"),
            ("chromaticities", None),
            ("chromaticities", exr.XY[::-1]),
            ("pixelAspectRatio", 2.0),
            (
                "displayWindow",
                (np.array([0, 0], dtype=np.int32), np.array([9, 7], dtype=np.int32)),
            ),
            ("compression", OpenEXR.PIZ_COMPRESSION),
            ("unexpected", "extra"),
        ):
            with self.subTest(name=name):
                header = exr.metadata(*exr.fixture())
                if value is None:
                    del header[name]
                else:
                    header[name] = value
                OpenEXR.File(header, {"RGB": self.pixels}).write(str(self.path))
                with self.assertRaises(ValueError):
                    self.verify()

    def test_modified_channels(self):
        modified = self.pixels.copy()
        modified[0, 0, 0] = 0.0
        for arr in (
            modified,
            self.pixels[:, :, ::-1].copy(),
            self.pixels.astype(np.float32),
            np.ones((4, 8, 4), dtype=np.float16),
        ):
            name = "RGB" if arr.shape[-1] == 3 else "RGBA"
            OpenEXR.File(exr.metadata(*exr.fixture()), {name: arr}).write(
                str(self.path)
            )
            with self.assertRaises(ValueError):
                self.verify()

    def test_stale_job(self):
        self.write()
        with self.assertRaises(ValueError):
            exr.verify(self.path, self.pixels, "f" * 64, self.engine, 1)
        with self.assertRaises(ValueError):
            exr.verify(self.path, self.pixels, self.job, self.engine, 128)
