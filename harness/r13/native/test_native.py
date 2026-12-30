"""Negative controls for the partition, native readback, seam metric and comparisons."""

import unittest
from unittest.mock import Mock
import numpy as np
import OpenEXR
from harness.r13.native import report as r, run
from harness.r12.colour.exr import verify


class Partition(unittest.TestCase):
    def setUp(self):
        self.a = np.ones((run.HEIGHT, run.WIDTH, 3), dtype=np.float16)

    def test_exact_coverage(self):
        parts = [(i, self.a * i) for i in range(run.COUNT)]
        film = r.stitch(reversed(parts))
        np.testing.assert_array_equal(
            film[::180, ::480, 0], np.arange(24).reshape(6, 4)
        )
        self.assertEqual(len(set(r.jobs())), 24)

    def test_overlap_gap_bounds(self):
        for indices in ([0, 0], range(23), [-1], [24], [True]):
            with self.assertRaises(ValueError):
                r.stitch((i, self.a) for i in indices)
        with self.assertRaises(ValueError):
            r.stitch([(0, self.a[0:1])])

    def test_seed_and_view(self):
        for changes in (
            dict(seeds=[1301]),
            dict(region=run.tile(1)["region"]),
            dict(samples=8),
            dict(camera={}),
        ):
            with self.assertRaises(ValueError):
                run.validate(0, dict(run.tile(0), **changes), {})
        with self.assertRaises(ValueError):
            run.validate(
                0,
                run.tile(0),
                dict(
                    region=dict(
                        full=[1920, 1080], offset=[1, 0], crop=[480, 180], samples=128
                    )
                ),
            )

    def test_windows_and_pixels(self):
        image = Mock(parts=[None])
        header = dict.fromkeys(("dataWindow", "displayWindow"), [[0, 0], [479, 179]])
        image.header.return_value = header
        image.channels.return_value = {"RGB": Mock(pixels=self.a)}
        self.assertIs(r.read_tile(image), self.a)
        for bad in (np.nan, -1, np.inf):
            self.a[1, 2, 0] = bad
            with self.assertRaises(ValueError):
                r.read_tile(image)
        self.a.fill(1)
        header["dataWindow"] = [[1, 0], [480, 179]]
        with self.assertRaises(ValueError):
            r.read_tile(image)

    def test_seam_axes(self):
        zero = np.zeros((135, 180, 3), dtype=np.uint8)
        a = zero.copy()
        a[90:] += 7
        a[:, 90:] += 2
        self.assertEqual(
            r.residual_steps(a, zero), dict(horizontal=[0, 7, 0], vertical=[0, 2, 0])
        )

    def test_field_steps(self):
        a = np.ones(r.full.SHAPE, dtype=np.uint8)
        b = a.copy()
        b[:, 480:] += 3
        b[900:] += 5
        steps = r.field_steps(a, b)
        self.assertEqual(len(steps), 8)
        self.assertEqual(steps.pop("x480"), [0, 3, 0])
        self.assertEqual(steps.pop("y900"), [0, 5, 0])
        self.assertTrue(all(v == [0, 0, 0] for v in steps.values()))

    def test_archived_frame(self):
        record = r.base.read(r.HERE / "evidence.json")
        path = r.HERE / "mitsuba.exr"
        a = OpenEXR.File(str(path)).channels()["RGB"].pixels
        self.assertEqual(
            verify(path, a, r.composite(), r.ENGINE, 128), record["format"]
        )
        for i, row in enumerate(record["tiles"]):
            x, y, w, h = run.tile(i)["region"]
            self.assertEqual(r.digest(a[y : y + h, x : x + w]), row["rgb16"])
        self.assertEqual(r.digest(a), record["format"]["rgb16"])

    def test_references(self):
        with self.assertRaises(ValueError):
            r.reference(r.HERE / "report.py", "0" * 64, 90, 120)
        report = r.base.read(r.HERE / "evidence.json")
        for name, roi, target in r.controls():
            for mode in ("raw", "filtered"):
                with r.Image.open(r.HERE / (mode + ".png")) as image:
                    pixels = np.array(image)[roi]
                self.assertEqual(
                    r.base.compare(pixels, target), report["scores"][name][mode + "128"]
                )
