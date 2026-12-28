"""Check published observations against the worker sources and frozen inputs."""

import gzip
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from PIL import Image

if __package__:
    from .fixtures import job, texture, VIEWS
    from .run import plan, hashfile, HERE
    from .verify_boxes import verify_job
else:
    from fixtures import job, texture, VIEWS
    from run import plan, hashfile, HERE
    from verify_boxes import verify_job
ROOT = HERE.parents[1] / "docs/stage-0/rendering"


class Campaign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [
            json.loads(line) for line in (ROOT / "runs.jsonl").read_text().splitlines()
        ]

    def test_manifest(self):
        captures = json.loads(gzip.decompress((ROOT / "captures.json.gz").read_bytes()))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "texture.png"
            texture(path)
            asset = hashfile(path)
        self.assertEqual(len(self.rows), 62)
        for r, args in zip(self.rows, plan(), strict=True):
            v, p, s, e = args
            self.assertEqual((r["view"], r["profile"], r["seed"], r["engine"]), args)
            data = job(v, p, s)
            self.assertEqual(r["adapter"], hashfile(HERE / (e + "_worker.py")))
            self.assertEqual(
                r["job"],
                hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest(),
            )
            self.assertEqual(
                r["texture"],
                asset if any(b["texture"] for b in data["boxes"]) else None,
            )
            self.assertEqual(r["exit"], 0)
            self.assertGreater(r["bytes"], 0)
            self.assertIsNone(r["gpu"])
            self.assertEqual(r["delivery"], "BLOCKED")
            audit = r["geometryAudit"]
            raw = captures[r["id"]]
            self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(), r["capture"])
            self.assertEqual(verify_job(data, json.loads(raw), e), audit)
            self.assertEqual(audit["bounds_status"], "MATCH")
            self.assertEqual(audit["camera_status"], "MATCH")
            self.assertEqual(audit["eligibility"], "BLOCKED")
            self.assertEqual(audit["lab08"], "NOT_RUN")

    def test_cohorts(self):
        metrics = json.loads((ROOT / "metrics.json").read_text())
        keys = ("view", "profile", "engine")
        self.assertEqual(len(metrics), 20)
        self.assertEqual(len({tuple(m[k] for k in keys) for m in metrics}), 20)
        for m in metrics:
            rows = [r for r in self.rows[2:] if all(m[k] == r[k] for k in keys)]
            self.assertEqual({r["seed"] for r in rows}, {101, 202, 303})
            self.assertEqual(m["n"], 3)
            wall = sum(r["wall_s"] for r in rows)
            self.assertAlmostEqual(m["meanWall"], wall / 3)
            self.assertAlmostEqual(m["throughputPerHour"], 10800 / wall)
            self.assertEqual(m["peakMiB"], max(r["peak_kib"] for r in rows) / 1024)

    def test_plates(self):
        for v in VIEWS:
            with Image.open(ROOT / "plates" / (v + ".png")) as im:
                self.assertEqual(im.size, (1286, 360))
                self.assertEqual(im.mode, "RGB")
                self.assertTrue(im.info["icc_profile"])
                im.load()
