import unittest
import numpy as np
from PIL import Image
import OpenEXR
from harness.r12.full import report as r
from harness.r12.colour.exr import verify


class FullFrame(unittest.TestCase):
    def test_archive(self):
        report = r.base.read(r.HERE / "evidence.json")
        usage = r.base.read(r.HERE / "usage.json")
        job = r.job()
        self.assertEqual(
            (job["samples"], job["resolution"], job["seeds"]), (8, [1920, 1080], [812])
        )
        detail = np.array(Image.open(r.HERE / "detail.png"))
        comparison = np.array(Image.open(r.HERE / "comparison.png"))
        self.assertEqual(detail.shape, (270, 540, 3))
        self.assertEqual(comparison.shape, (720, 1280, 3))
        for name in ["detail", "comparison"]:
            self.assertEqual(
                r.base.digest((r.HERE / (name + ".png")).read_bytes()), report[name]
            )
        for i, e in enumerate(r.ENGINES):
            row = report["engines"][e]
            u = usage[e]
            self.assertEqual(u["render"]["job"], r.key(job))
            self.assertEqual(u["render"]["engine"], e)
            self.assertTrue(
                0 < u["render"]["seconds"] < 540 and u["filter_seconds"] > 0
            )
            path = r.HERE / (e + ".exr")
            pixels = OpenEXR.File(str(path)).channels()["RGB"].pixels
            self.assertEqual(verify(path, pixels, r.key(job), e, 8), row["format"])
            png = r.HERE / (e + ".png")
            self.assertEqual(r.base.digest(png.read_bytes()), row["display"])
            with Image.open(png) as image:
                self.assertEqual(image.info["srgb"], 0)
                self.assertEqual(image.size, (1920, 1080))
                filtered = np.array(image)
            raw = (r.crop.HERE / (e + ".rgb16")).read_bytes()
            target = np.frombuffer(raw, dtype="<f2").reshape(135, 180, 3)
            r.check_region(e, target)
            strip = np.hstack(
                [r.encode(pixels[r.ROI]), filtered[r.ROI], r.encode(target)]
            )
            np.testing.assert_array_equal(strip, detail[i * 135 : (i + 1) * 135])
            stats = row["measures"]
            for index, name in enumerate(("raw", "filtered")):
                self.assertEqual(
                    r.base.compare(
                        strip[:, index * 180 : index * 180 + 180], strip[:, 360:]
                    ),
                    stats["crop"][name],
                )
            held, prior = r.reference(e)
            left, right = np.hsplit(comparison[i * 360 : (i + 1) * 360], 2)
            np.testing.assert_array_equal(left, prior["filtered"])
            for name, value in (
                ("preview_raw", prior["raw"]),
                ("preview_filtered", left),
                ("native_filtered", right),
                ("native_raw", r.base.display(r.reduce_linear(pixels))),
            ):
                self.assertEqual(stats["reduced"][name], r.base.compare(value, held))

    def test_reject_swapped_crop(self):
        data = np.fromfile(r.crop.HERE / "cycles.rgb16", dtype="<f2").reshape(
            135, 180, 3
        )
        with self.assertRaises(ValueError):
            r.check_region("mitsuba", data)
        data[0, 0] = 0
        with self.assertRaises(ValueError):
            r.check_region("cycles", data)

    def test_linear_reduction(self):
        data = np.zeros(r.SHAPE, dtype=np.float16)
        data[2, 2] = 9
        data[-1, -1] = 18
        result = r.reduce_linear(data)
        np.testing.assert_array_equal(result[0, 0], [1, 1, 1])
        np.testing.assert_array_equal(result[-1, -1], [2, 2, 2])
        self.assertEqual(result.sum(), 9)
        for value in (-1, np.nan, np.inf):
            data[0, 0] = value
            with self.assertRaises(ValueError):
                r.reduce_linear(data)

    def test_display(self):
        x = np.linspace(0, 0.5, 360 * 640 * 3).reshape(360, 640, 3)
        np.testing.assert_array_equal(r.encode(x), r.base.display(x))
