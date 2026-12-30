from copy import deepcopy
import unittest
import numpy as np
from PIL import Image

from harness.r12.region import report as r


class Region(unittest.TestCase):
    def setUp(self):
        self.record = r.base.read(r.HERE / "evidence.json")
        self.request = r.job()

    def test_pair(self):
        self.assertEqual(self.record["delivery"], "BLOCKED")
        self.assertEqual(self.record["profile"], "PREVIEW_REGION")
        self.assertEqual(self.record["bounds"], [870, 270, 180, 135])
        self.assertEqual(self.record["job"], r.key(self.request))
        self.assertEqual(set(self.record["engines"]), set(r.ENGINES))
        self.assertEqual(self.request["seeds"], [812])
        self.assertEqual(self.request["samples"], 128)
        self.assertEqual(self.request["resolution"], [1920, 1080])
        usage = r.base.read(r.HERE / "usage.json")
        prior = r.base.read(r.base.HERE / "evidence.json")["views"]["FX04A"]
        images = []
        for engine in r.ENGINES:
            row = self.record["engines"][engine]
            self.assertEqual(row["worker"], r.base.digest(r.worker(engine).encode()))
            self.assertEqual(row["settings"], r.expected(engine))
            self.assertEqual(row["capture"], prior[engine]["capture"])
            self.assertEqual(
                row["windows"],
                {k: [[0, 0], [179, 134]] for k in ("dataWindow", "displayWindow")},
            )
            raw = (r.HERE / (engine + ".rgb16")).read_bytes()
            self.assertEqual(row["rgb16"], r.base.digest(raw))
            images.append(
                r.display(np.frombuffer(raw, dtype="<f2").reshape(135, 180, 3))
            )
            self.assertEqual(usage[engine]["job"], self.record["job"])
            self.assertEqual(usage[engine]["engine"], engine)
            self.assertTrue(
                0 < usage[engine]["seconds"] < 540 and usage[engine]["peak_rss_kib"] > 0
            )
        self.assertEqual(self.record["display_gap"], r.base.compare(*images))
        path = r.HERE / "pair.png"
        self.assertEqual(self.record["plate"], r.base.digest(path.read_bytes()))
        with Image.open(path) as im:
            self.assertEqual(im.info["srgb"], 0)
            np.testing.assert_array_equal(np.array(im), np.hstack(images))

    def test_native_coordinates(self):
        data = self.record["engines"]
        mi = data["mitsuba"]["settings"]
        cy = data["cycles"]["settings"]
        left, bottom, right, top = cy["bounds"]
        w, h = mi["full"]
        self.assertEqual(cy["full"], mi["full"])
        self.assertEqual(
            [w * left, h * (1 - top), w * (right - left), h * (top - bottom)],
            mi["offset"] + mi["crop"],
        )
        self.assertEqual(mi["offset"] + mi["crop"], self.request["region"])

    def observation(self, engine):
        row = deepcopy(self.record["engines"][engine])
        objects = {
            name: dict(obj, uv=[list(map(float, p)) for p in obj["uv"]])
            for name, obj in self.request["objects"].items()
        }
        return dict(
            row["capture"], objects=objects, region=row["settings"], view="Primary"
        )

    def test_reject_mismatched_readback(self):
        for engine in r.ENGINES:
            valid = self.observation(engine)
            r.verify(engine, self.request, valid)
            for change in [
                {"full": [180, 135]},
                {"samples": 8},
                {"crop": 1},
                {"offset": [871, 270]},
            ]:
                altered = deepcopy(valid)
                altered["region"].update(change)
                with self.assertRaises(ValueError):
                    r.verify(engine, self.request, altered)
            valid["world"][0][3] += 0.01
            with self.assertRaises(ValueError):
                r.verify(engine, self.request, valid)

    def test_reject_job_drift(self):
        for change in [
            {"region": [870, 675, 180, 135]},
            {"view": "FX04B"},
            {"resolution": [180, 135]},
            {"seeds": [813]},
        ]:
            with self.assertRaises(ValueError):
                r.verify("cycles", self.request | change, self.observation("cycles"))

    def test_bad_buffer(self):
        for a in (
            np.ones((135, 180, 3)),
            np.ones((180, 135, 3), dtype="<f2"),
            np.zeros((135, 180, 3), dtype="<f2"),
            np.full((135, 180, 3), np.nan, dtype="<f2"),
        ):
            with self.assertRaises(ValueError):
                r.display(a)


class IndependentSeed(unittest.TestCase):
    def test_holdout(self):
        from harness.r12.region import holdout

        path = r.HERE / "repeat"
        data = r.base.read(path / "evidence.json")
        self.assertEqual(data["seed"], 813)
        self.assertEqual(data["job"], r.key(r.job(813)))
        prior = r.base.read(r.HERE / "evidence.json")
        for engine in r.ENGINES:
            row = data["engines"][engine]
            raw = (path / f"{engine}.rgb16").read_bytes()
            self.assertEqual(r.base.digest(raw), row["rgb16"])
            self.assertNotEqual(row["rgb16"], prior["engines"][engine]["rgb16"])
            pixels = np.frombuffer(raw, dtype="<f2").reshape(135, 180, 3)
            self.assertEqual(holdout.measure(engine, pixels), row["scores"])
            self.assertLess(
                row["scores"]["filtered"]["mae"], row["scores"]["raw"]["mae"]
            )

    def test_seed(self):
        for value in (True, 812.0, 0, 814):
            with self.assertRaises(ValueError):
                r.job(value)
