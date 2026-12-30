"""Synthetic sheet and receipt controls. No human scores."""

from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from packet import ENGINES, PROFILES, SLOTS, prepare, validate


def pin(path):
    return sha256(path.read_bytes()).hexdigest()


class TestReview(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())) / "packet"
        self.images = {
            f"{e}-{p}": bytes([i, j])
            for i, e in enumerate(ENGINES)
            for j, p in enumerate(PROFILES)
        }
        self.enterContext(patch("packet.inventory", return_value=self.images))
        self.index = prepare(self.root)
        self.receipts = {}
        for slot in SLOTS:
            path = self.sheet(slot)
            text = path.read_text()
            self.assertTrue(all(e not in text for e in ENGINES))
            rows = json.loads(text)["candidates"]
            for row in rows:
                row["scores"] = dict.fromkeys(row["scores"], 3)
            self.write(slot, rows)

    def sheet(self, slot):
        return self.root / slot / "sheet.json"

    def write(self, slot, rows):
        path = self.sheet(slot)
        path.write_text(json.dumps(dict(candidates=rows)))
        self.receipts[slot] = ["qa-" + slot, pin(path)]

    def check(self):
        return validate(self.root, self.index, self.receipts)

    def test_disagreement(self):
        rows = json.loads(self.sheet("A").read_bytes())["candidates"]
        rows[0]["scores"]["lighting_shadow"] = 0
        rows[0]["defect_ref"] = "synthetic"
        self.write("A", rows)
        response = self.check()
        self.assertEqual(response["delivery"], "BLOCKED")
        self.assertEqual(
            [v for v in response["disagreements"].values() if v], [["lighting_shadow"]]
        )

    def test_same_reviewer(self):
        self.receipts["B"][0] = " QA-a "
        with self.assertRaises(ValueError):
            self.check()

    def test_stale(self):
        for path in (
            self.sheet("A"),
            self.root / "private.json",
            next((self.root / "B").glob("*.png")),
        ):
            prior = path.read_bytes()
            path.write_bytes(prior + b" ")
            with self.assertRaises(ValueError):
                self.check()
            path.write_bytes(prior)
        self.images["cycles-24"] = b"changed"
        with self.assertRaises(ValueError):
            self.check()

    def test_incomplete(self):
        rows = json.loads(self.sheet("A").read_bytes())["candidates"]
        for score in (None, False, -1, 4, 1.0, 1):
            rows[0]["scores"]["detail_noise"] = score
            self.write("A", rows)
            with self.assertRaises(ValueError):
                self.check()

    def test_swaps(self):
        rows = json.loads(self.sheet("A").read_bytes())["candidates"]
        self.write("B", rows)
        with self.assertRaises(ValueError):
            self.check()
        rows[0]["pair"] = rows[2]["pair"]
        self.write("A", rows)
        with self.assertRaises(ValueError):
            self.check()

    def test_forged_labels(self):
        private = json.loads((self.root / "private.json").read_text())
        a, b, *_ = private["A"].values()
        a["label"], b["label"] = b["label"], a["label"]
        path = self.root / "private.json"
        path.write_text(json.dumps(private))
        self.index = pin(path)
        with self.assertRaises(ValueError):
            self.check()

    def test_extra_material(self):
        (self.root / "A" / "labels.json").write_text("{}")
        with self.assertRaises(ValueError):
            self.check()

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            prepare(self.root)
