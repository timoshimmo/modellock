"""Private simulation only. All filled fields below are test vectors."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from harness.r11.blind import packet as p


class Packet(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.images = p.inventory()

    def setUp(self):
        self.enterContext(patch.object(p, "inventory", return_value=self.images))
        self.root = Path(self.enterContext(TemporaryDirectory())) / "review"
        self.index = p.prepare(self.root)
        self.receipts = {}
        for slot in p.SLOTS:
            sheet = self.sheet(slot)
            self.assertFalse(any(x in sheet.read_text() for x in p.VIEWS + p.ENGINES))
            rows = json.loads(sheet.read_bytes())["candidates"]
            for row in rows:
                self.assertTrue(all(v is None for v in row["scores"].values()))
                row["scores"] = dict.fromkeys(p.FIELDS, 3)
            self.update(slot, rows)

    def sheet(self, slot):
        return self.root / slot / "sheet.json"

    def update(self, slot, rows):
        path = self.sheet(slot)
        path.write_text(json.dumps(dict(candidates=rows)))
        self.receipts[slot] = ["synthetic-" + slot, p.digest(path.read_bytes())]

    def check(self):
        return p.validate(self.root, self.index, self.receipts)

    def test_adjudication(self):
        rows = json.loads(self.sheet("A").read_bytes())["candidates"]
        rows[0]["scores"]["detail_noise"] = 2
        rows[0]["defect_ref"] = "simulation"
        self.update("A", rows)
        report = self.check()
        self.assertEqual(report["delivery"], "BLOCKED")
        self.assertEqual(report["review"], "ADJUDICATION_PENDING")
        self.assertEqual(len(report["disagreements"]), 10)
        self.assertEqual(
            [v for v in report["disagreements"].values() if v], [["detail_noise"]]
        )

    def test_identity(self):
        for ref in [" SYNTHETIC-a ", "pending", "\t"]:
            self.receipts["B"][0] = ref
            with self.assertRaises(ValueError):
                self.check()

    def test_frames(self):
        first, second, *_ = list((self.root / "A").glob("*.png"))
        original = first.read_bytes()
        first.write_bytes(second.read_bytes())
        with self.assertRaises(ValueError):
            self.check()
        first.write_bytes(original)
        (self.root / "A" / "names.json").write_text("{}")
        with self.assertRaises(ValueError):
            self.check()

    def test_duplicate_keys(self):
        path = self.sheet("A")
        path.write_bytes(b'{"candidates":[],' + path.read_bytes()[1:])
        self.receipts["A"][1] = p.digest(path.read_bytes())
        with self.assertRaises(ValueError):
            self.check()

    def test_cross_view_pairing(self):
        path = self.root / "private.json"
        index = json.loads(path.read_bytes())
        rows = json.loads(self.sheet("A").read_bytes())["candidates"]
        rows[0]["pair"], rows[2]["pair"] = rows[2]["pair"], rows[0]["pair"]
        for row in rows:
            index["slots"]["A"][row["token"]]["pair"] = row["pair"]
        path.write_text(json.dumps(index))
        self.index = p.digest(path.read_bytes())
        self.update("A", rows)
        with self.assertRaises(ValueError):
            self.check()

    def test_scores_and_defects(self):
        rows = json.loads(self.sheet("A").read_bytes())["candidates"]
        for bad in (None, True, -1, 4, 2.5, 1):
            rows[0]["scores"]["material_uv"] = bad
            self.update("A", rows)
            with self.assertRaises(ValueError):
                self.check()

    def test_stale_receipts(self):
        for path in [self.sheet("A"), self.root / "private.json"]:
            data = path.read_bytes()
            path.write_bytes(data + b" ")
            with self.assertRaises(ValueError):
                self.check()
            path.write_bytes(data)
        with self.assertRaises(FileExistsError):
            p.prepare(self.root)

    def test_reused_candidate(self):
        rows = json.loads(self.sheet("B").read_bytes())["candidates"]
        rows[1] = rows[0]
        self.update("B", rows)
        with self.assertRaises(ValueError):
            self.check()

    def test_archived_report(self):
        expected = json.loads((Path(p.__file__).parent / "evidence.json").read_bytes())
        self.assertEqual(p.summary(), expected)
        self.assertEqual(expected["human_returns"], 0)


class Inputs(TestCase):
    def test_wrong_source(self):
        with patch.object(p, "REPORT", "0" * 64), self.assertRaises(ValueError):
            p.inventory()
        with patch.object(p, "PLATE", "0" * 64), self.assertRaises(ValueError):
            p.inventory()
