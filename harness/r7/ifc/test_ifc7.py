"""Offline consistency and negative controls. No model I/O."""

from hashlib import sha256
import json
from pathlib import Path
from unittest import TestCase
from record import check
from spec import PIN, design


class IFC(TestCase):
    def setUp(self):
        self.rows = json.loads(Path(__file__).with_name("evidence.json").read_bytes())

    def test_replays(self):
        for case, row in self.rows.items():
            self.assertEqual(check(case, row), row.pop("maximum_distance_m"))
            runs = row.pop("runs")
            self.assertEqual(len(runs), 2)
            self.assertEqual(row["design_sha256"], PIN)
            self.assertEqual(
                (row["reader"], row["writer"], row["schema"]),
                ("0.8.4", "Bonsai 0.8.5", "IFC4"),
            )
            self.assertTrue(row["ids_match"])
            self.assertEqual(row["validation_statements"], 0)
            self.assertEqual(row["delivery"], "BLOCKED")
            payload = (
                json.dumps(row, sort_keys=True, indent=2, allow_nan=False) + "\n"
            ).encode()
            seen = set()
            for run in runs:
                ids = run["ids"]
                self.assertEqual(set(ids), set(design(case)["inventory"]["solids"]))
                seen.update(ids.values())
                self.assertEqual(
                    run["files"]["readback.json"],
                    dict(bytes=len(payload), sha256=sha256(payload).hexdigest()),
                )
                for name in ("native.ifc", "ids.json"):
                    self.assertRegex(run["files"][name]["sha256"], r"^[a-f0-9]{64}$")
                    self.assertGreater(run["files"][name]["bytes"], 0)
            self.assertEqual(len(seen), 24)

    def test_invalid_vertex(self):
        r = self.rows["FX01"]
        vertex = next(
            point for point in r["meshes"]["deck"]["vertices"] if point[0] == 0
        )
        for choice in (False, float("nan"), float("inf")):
            vertex[0] = choice
            with self.assertRaisesRegex(ValueError, "invalid vertex"):
                check("FX01", r)

    def test_winding(self):
        r = self.rows["FX01"]
        r["meshes"]["deck"]["faces"][0].reverse()
        with self.assertRaises(ValueError):
            check("FX01", r)

    def test_wrong_unit(self):
        r = self.rows["FX02"]
        r["meshes"]["east"]["vertices"][0][0] *= 1000
        with self.assertRaises(ValueError):
            check("FX02", r)

    def test_missing_occurrence(self):
        r = self.rows["FX01"]
        del r["meshes"]["unit1.arm"]
        with self.assertRaises(ValueError):
            check("FX01", r)

    def test_style(self):
        r = self.rows["FX02"]
        r["meshes"]["deck"]["surface_styles"] = []
        with self.assertRaises(ValueError):
            check("FX02", r)
