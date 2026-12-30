import json
import unittest

import numpy as np
from PIL import Image
from harness.r8.quality import report as r


class Quality(unittest.TestCase):
    def test_frames(self):
        report = json.loads((r.HERE / "evidence.json").read_bytes())
        self.assertEqual(
            (report["delivery"], report["approval"]), ("BLOCKED", "PENDING")
        )
        plate = r.HERE / "comparison.png"
        self.assertEqual(r.digest(plate.read_bytes()), report["plate"])
        rows = np.array(Image.open(plate))
        self.assertEqual(rows.shape, (768, 576, 3))
        np.testing.assert_array_equal(
            rows[:192], np.array(Image.open(r.trial.HERE / "pair.png"))
        )
        mask = np.char.startswith(r.labels().astype(str), "unit")
        self.assertEqual(int(mask.sum()), report["bench_pixels"])
        usage = json.loads((r.HERE / "usage.json").read_bytes())
        for i, engine in enumerate(r.ENGINES):
            col = rows[:, 288 * i : 288 * (i + 1)]
            seen = set()
            for spp in (24, 192):
                tag = f"{engine}-{spp}"
                job = r.bind(*r.inputs())
                job["samples"] = spp
                row = report["profiles"][tag]
                self.assertEqual(row["job"], r.trial.digest(job))
                r.validate_usage(usage[tag], engine, spp)
                frames = []
                for seed in job["seeds"]:
                    raw = (r.HERE / f"{tag}-{seed}.rgb16").read_bytes()
                    self.assertNotIn(r.digest(raw), seen)
                    seen.add(r.digest(raw))
                    frames.append(
                        np.frombuffer(raw, dtype="<f2")
                        .reshape(192, 288, 3)
                        .astype(float)
                    )
                self.assertEqual(
                    row["rgb16"], [r.digest(a.astype("<f2").tobytes()) for a in frames]
                )
                self.assertEqual(row["raw_seed_delta"], r.sample_delta(*frames))
                mean = np.mean(frames, axis=0)
                for legacy in (True, False):
                    frame = r.display(mean, legacy)
                    self.assertEqual(
                        row["legacy" if legacy else "mapped"], r.metrics(frame, mask)
                    )
                    if legacy or spp == 192:
                        start = 0 if spp == 24 else (192 if legacy else 384)
                        np.testing.assert_array_equal(col[start : start + 192], frame)
                path = r.HERE / (tag + ".png")
                self.assertEqual(row["png"], r.digest(path.read_bytes()))
                final = np.array(Image.open(path))
                self.assertEqual(row["filtered"], r.metrics(final, mask))
                if spp == 192:
                    np.testing.assert_array_equal(col[576:], final)
                    low = report["profiles"][engine + "-24"]
                    self.assertEqual(row["capture"], low["capture"])
                    for key in ("mae", "p95"):
                        self.assertLess(
                            row["raw_seed_delta"][key], low["raw_seed_delta"][key]
                        )
                    self.assertEqual(row["filtered"]["saturated_pixels"], 0)

    def test_invalid(self):
        for v in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                r.display(np.full((192, 288, 3), v))
        with self.assertRaises(ValueError):
            r.metrics(np.zeros((2, 2, 3)), np.zeros((2, 2), bool))
        for change in [
            dict(seconds=True),
            dict(seconds=0),
            dict(engine="cycles"),
            dict(spp=24),
        ]:
            with self.assertRaises(ValueError):
                r.validate_usage(
                    dict(engine="mitsuba", spp=192, seconds=1, peak_rss_kib=42)
                    | change,
                    "mitsuba",
                    192,
                )

    def test_saturation_is_global(self):
        image = np.array([[[255, 255, 0], [0, 0, 0]]])
        m = r.metrics(image, np.array([[False, True]]))
        self.assertEqual(m["saturated_pixels"], 1)
        self.assertEqual(m["bench_median_code"], 0)
