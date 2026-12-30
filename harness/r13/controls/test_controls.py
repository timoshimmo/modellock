import unittest
from copy import deepcopy

import numpy as np

from harness.r13.controls import report as r


class Controls(unittest.TestCase):
    def setUp(self):
        self.data = r.base.read(r.HERE / "evidence.json")

    def test_controls(self):
        self.assertEqual(self.data["delivery"], "BLOCKED")
        self.assertEqual(self.data["profile"], "PREVIEW_REGION")
        self.assertEqual(self.data["seed"], 913)
        self.assertEqual(
            self.data["worker"], r.base.digest(r.worker("cycles").encode())
        )
        self.assertEqual(r.OFFSETS, ((420, 180), (840, 810), (1140, 360)))
        self.assertEqual(set(self.data["regions"]), {f"{x}-{y}" for x, y in r.OFFSETS})
        prior = r.base.read(r.base.HERE / "evidence.json")["views"]["FX04A"]["cycles"]
        prior_pixels, filtered = r.baselines()
        for x, y in r.OFFSETS:
            name = f"{x}-{y}"
            job = r.request(x, y)
            row = self.data["regions"][name]
            self.assertEqual(job["seeds"], [913])
            self.assertEqual(job["samples"], 128)
            self.assertEqual(job["resolution"], [1920, 1080])
            self.assertEqual(row["job"], r.key(job))
            self.assertEqual(row["bounds"], [x, y, 120, 90])
            self.assertEqual(row["capture"], prior["capture"])
            self.assertEqual(r.key(row["settings"]), r.key(r.settings(x, y)))
            left, bottom, right, top = np.array(
                row["settings"]["bounds"], dtype="f4"
            ) * np.array([1920, 1080, 1920, 1080], dtype="f4")
            self.assertEqual(
                [left, 1080 - top, right - left, top - bottom], row["bounds"]
            )
            self.assertEqual(
                row["windows"],
                {k: [[0, 0], [119, 89]] for k in ("dataWindow", "displayWindow")},
            )
            raw = (r.HERE / f"{name}.rgb16").read_bytes()
            self.assertEqual(row["rgb16"], r.base.digest(raw))
            reference = r.full.encode(
                np.frombuffer(raw, dtype="<f2").reshape(90, 120, 3)
            )
            self.assertEqual(
                row["scores"]["raw"],
                r.base.compare(
                    r.full.encode(prior_pixels[y : y + 90, x : x + 120]), reference
                ),
            )
            self.assertEqual(
                row["scores"]["filtered"],
                r.base.compare(filtered[y : y + 90, x : x + 120], reference),
            )
            self.assertEqual(
                r.raw_pixels(np.frombuffer(raw, dtype="<f2").reshape(90, 120, 3)), raw
            )

    def test_reject_wrong_control(self):
        x, y = r.OFFSETS[0]
        job = r.request(x, y)
        row = self.data["regions"][f"{x}-{y}"]
        objects = {
            name: dict(obj, uv=[list(map(float, p)) for p in obj["uv"]])
            for name, obj in job["objects"].items()
        }
        valid = dict(
            row["capture"], objects=objects, region=row["settings"], view="Primary"
        )
        self.assertEqual(r.verify(x, y, job, valid), row["capture"])
        with self.assertRaises(ValueError):
            r.verify(x, y, dict(job, seeds=[812]), valid)
        for change in (
            dict(bounds=r.settings(840, 810)["bounds"]),
            dict(samples=8),
            dict(crop=False),
            dict(scale=50),
        ):
            with self.assertRaises(ValueError):
                r.verify(x, y, job, dict(valid, region=dict(valid["region"], **change)))
        shifted = deepcopy(valid)
        shifted["world"][0][3] += 0.001
        with self.assertRaises(ValueError):
            r.verify(x, y, job, shifted)

    def test_reject_invalid_pixels(self):
        for pixels in (
            np.ones((120, 90, 3), dtype="f2"),
            np.full((90, 120, 3), np.nan, dtype="f2"),
            np.zeros((90, 120, 3), dtype="f2"),
        ):
            with self.assertRaises(ValueError):
                r.raw_pixels(pixels)
