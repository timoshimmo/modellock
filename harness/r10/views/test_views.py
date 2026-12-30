import unittest
import numpy as np
from PIL import Image
from harness.r10.views import report as r


class Preview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = r.read(r.HERE / "evidence.json")

    def test_matrix(self):
        self.assertEqual(self.evidence["order"], list(map(list, r.schedule())))
        self.assertEqual(self.evidence["delivery"], "BLOCKED")
        self.assertEqual(self.evidence["approval"], "PENDING")
        usage = r.read(r.HERE / "usage.json")
        frames = set()
        for view, engine in r.schedule():
            job = r.scene(view)
            item = self.evidence["views"][view][engine]
            self.assertEqual(item["job"], r.key(job))
            self.assertEqual(item["worker"], r.digest(r.adapter(engine).encode()))
            self.assertEqual(item["capture"]["world"][0][3], job["eye"][0])
            self.assertEqual(job["resolution"], [640, 360])
            self.assertEqual(job["samples"], 16)
            self.assertEqual(job["seeds"], [710])
            self.assertNotIn(item["rgb16"], frames)
            frames.add(item["rgb16"])
            record = usage[view + "-" + engine]
            self.assertEqual(record["engine"], engine)
            self.assertEqual(record["job"], item["job"])
            self.assertTrue(0 < record["seconds"] < 540)
            self.assertGreater(record["peak_rss_kib"], 0)
        self.assertEqual(len(frames), 12)

    def test_offscreen(self):
        job = r.scene("FX03")
        caster = job["objects"].pop("caster")
        self.assertTrue(all(p[1] < job["eye"][1] for p in caster["vertices"]))
        job["view"] = "omitted"
        self.assertEqual(job, r.scene("omitted"))
        for engine in r.ENGINES:
            self.assertGreater(self.evidence["caster"][engine]["mae"], 0)

    def test_stale_view(self):
        a, b = map(r.scene, ("FX04A", "FX04B"))
        self.assertEqual(a["objects"], b["objects"])
        self.assertNotEqual(r.key(a), r.key(b))
        self.assertEqual(a["extras"], b["extras"])
        for engine in r.ENGINES:
            record = self.evidence["views"]["FX04A"][engine]["capture"]
            objects = {
                name: dict(obj, uv=[list(map(float, p)) for p in obj["uv"]])
                for name, obj in a["objects"].items()
            }
            full = dict(record, view="Primary", objects=objects)
            self.assertEqual(r.capture(a, engine, full), record)
            with self.assertRaises(ValueError):
                r.capture(b, engine, full)
            swapped = self.evidence["views"]["FX04B"][engine]["rgb16"]
            with self.assertRaises(ValueError):
                r.verify_frame("FX04A", engine, r.key(a), swapped)

    def test_plate_pixels(self):
        for name, sha in self.evidence["plates"].items():
            path = r.HERE / (name + ".png")
            self.assertEqual(r.digest(path.read_bytes()), sha)
            with Image.open(path) as im:
                self.assertEqual(im.info["srgb"], 0)
                self.assertEqual(im.mode, "RGB")
                array = np.array(im)
            self.assertEqual(array.shape, (720 if name == "caster" else 1800, 1280, 3))
            for i, row in enumerate(np.split(array, len(array) // 360)):
                left, right = np.hsplit(row, 2)
                if name == "caster":
                    self.assertEqual(
                        r.compare(left, right), self.evidence["caster"][r.ENGINES[i]]
                    )
                else:
                    data = self.evidence["views"][r.VIEWS[i]]
                    self.assertEqual(r.compare(left, right), data[name + "_gap"])
                    for e, frame in zip(r.ENGINES, (left, right), strict=True):
                        self.assertEqual(r.metrics(frame), data[e][name])

    def test_invalid_pixels(self):
        for value in (-1, 0, np.nan, np.inf):
            with self.assertRaises(ValueError):
                r.display(np.full((360, 640, 3), value))

    def test_unknown(self):
        with self.assertRaises(ValueError):
            r.scene("customer")
