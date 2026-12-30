import json
from copy import deepcopy
from unittest import TestCase
from harness.r10.camera import replay as r


class Camera(TestCase):
    def setUp(self):
        self.record = json.loads((r.HERE / "evidence.json").read_bytes())
        self.cases = self.record["cases"]

    def test_reconcile(self):
        self.assertEqual(r.summarize(self.cases), self.record)
        for case, row in self.cases.items():
            self.assertIsNone(row["imported"]["active"])
            self.assertEqual(row["imported"]["resolution"], [1920, 1080])
            self.assertEqual(row["source"]["resolution"], [900, 600])
            self.assertEqual(row["source"]["shift"], row["imported"]["shift"])
            obs = self.record["measurements"][case]
            self.assertEqual(
                obs["staged"]["changed"], ["active", "clip", "projection", "world"]
            )
            self.assertEqual(obs["source"]["changed"], [])
            for item in obs.values():
                self.assertEqual(item["delivery"], "BLOCKED")

    def test_off_axis(self):
        obs = self.record["measurements"]["shift"]
        # Horizontal fit, top-left raster origin and a signed -1/16 vertical shift.
        for key, aspect in [("source", 3 / 2), ("imported", 16 / 9), ("staged", 3 / 2)]:
            x, y = obs[key]["axis_full_frame_xy"]
            self.assertAlmostEqual(x, 0.5 - 0.125)
            self.assertAlmostEqual(y, 0.5 - aspect / 16)
        crop = self.record["measurements"]["crop"]
        self.assertEqual(
            crop["source"]["axis_full_frame_xy"], crop["staged"]["axis_full_frame_xy"]
        )
        self.assertTrue(r.FRAMING <= set(crop["imported"]["changed"]))

    def test_each_framing_change_blocks(self):
        source = self.cases["crop"]["source"]
        for key in r.FRAMING | {
            "active",
            "shift",
            "lens",
            "logical_id",
            "clip",
            "sensor",
            "world",
        }:
            obs = source | {key: None}
            diff = r.compare("crop", source, obs)
            self.assertEqual(diff["changed"], [key])
            self.assertEqual(diff["delivery"], "BLOCKED")
        self.assertEqual(
            r.compare("crop", source, source | {"crop": 1})["changed"], ["crop"]
        )

    def test_malformed_or_unbound(self):
        source = self.cases["control"]["source"]
        for key, value in [
            ("projection", []),
            ("lens", float("nan")),
            ("type", "ORTHO"),
        ]:
            with self.assertRaises(ValueError):
                r.compare("control", source, source | {key: value})
        for key in source:
            partial = deepcopy(source)
            del partial[key]
            with self.assertRaises(ValueError):
                r.compare("control", source, partial)
        with self.assertRaises(ValueError):
            r.compare("crop", source, source)

    def test_unauthorized_rebind(self):
        self.cases["shift"]["staged"]["active"] = "Primary"
        with self.assertRaises(ValueError):
            r.summarize(self.cases)

    def test_receipts(self):
        receipts = json.loads((r.HERE / "receipts.json").read_bytes())
        self.assertEqual(
            set(receipts),
            {f"{case}.{ext}" for case in self.cases for ext in ("blend", "fbx")},
        )
        self.assertEqual(len({item["sha256"] for item in receipts.values()}), 6)
        for item in receipts.values():
            self.assertRegex(item["sha256"], "^[0-9a-f]{64}$")
            self.assertGreater(item["bytes"], 0)
