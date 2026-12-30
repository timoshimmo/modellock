from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from PIL import Image
from harness.r11.preview import report as r


class Preview(unittest.TestCase):
    def test_evidence(self):
        report = r.read(r.HERE / "evidence.json")
        self.assertEqual(
            report["order"],
            {
                str(seed): [list(pair) for pair in r.schedule(seed)]
                for seed in (711, 712)
            },
        )
        self.assertEqual(
            report["split"], dict(single=710, pooled=[710, 711], reference=712)
        )
        times = r.read(r.HERE / "usage.json")
        plates = r.plates()
        for name in ("pooled", "reference"):
            path = r.HERE / (name + ".png")
            self.assertEqual(r.base.digest(path.read_bytes()), report[name])
            with Image.open(path) as im:
                self.assertEqual(im.info["srgb"], 0)
                plates[name] = np.array(im)
        for v in r.PAIRED:
            for e in r.ENGINES:
                record = report["views"][v][e]
                frames = record["frames"]
                self.assertEqual(len(set(a["rgb16"] for a in frames.values())), 3)
                prior = r.read(r.base.HERE / "evidence.json")["views"][v][e]
                self.assertEqual(frames["710"]["rgb16"], prior["rgb16"])
                stats = times[v + "-" + e]
                self.assertGreater(stats["filter_seconds"], 0)
                self.assertEqual(
                    stats["seconds"],
                    r.summarize([a["seconds"] for a in stats["batches"].values()]),
                )
                for s in r.ALL:
                    job = r.job_for(v, s)
                    row = frames[str(s)]
                    self.assertEqual(row["job"], r.key(job))
                    self.assertEqual(row["capture"], r.key(prior["capture"]))
                    usage = stats["batches"][str(s)]
                    self.assertEqual((usage["engine"], usage["job"]), (e, row["job"]))
                    self.assertTrue(
                        0 < usage["seconds"] < 540 and usage["peak_rss_kib"] > 0
                    )
                scores = r.scores(
                    *(
                        r.tile(plates[n], v, e)
                        for n in ("raw", "filtered", "pooled", "reference")
                    )
                )
                self.assertEqual(record["scores"], scores)

    def test_schedule(self):
        for seed in r.SEEDS:
            order = r.schedule(seed)
            self.assertEqual(len(set(order)), 10)
            for index, view in enumerate(r.PAIRED):
                self.assertEqual(
                    set(order[2 * index : 2 * index + 2]),
                    {(view, e) for e in r.ENGINES},
                )
        for view, seed in (
            ("omitted", 711),
            ("FX02", True),
            ("FX04B", 711.0),
            ("FX03", 713),
        ):
            with self.assertRaises(ValueError):
                r.job_for(view, seed)

    def test_display_signed_difference(self):
        a = np.zeros((360, 640, 3), dtype=np.uint8)
        b = np.full_like(a, 255)
        scores = r.scores(a, b, a, b)
        self.assertEqual(scores["pooled"]["mae"], 255)
        self.assertEqual(scores["single"]["mae"], 0)
        with self.assertRaises(ValueError):
            r.scores(a, b, a, b[:1])

    def test_invalid_summary(self):
        for seq in ([1, 2], [0, 2, 3], [1, 2, float("nan")]):
            with self.assertRaises(ValueError):
                r.summarize(seq)

    def test_changed_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "receipt.json").write_text('{"capture.json":"old"}')
            with (
                patch.object(r, "receipt", return_value={"capture.json": "new"}),
                self.assertRaises(ValueError),
            ):
                r.collect(folder, "FX04A", "mitsuba", 711)
