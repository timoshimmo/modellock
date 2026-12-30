import json
from pathlib import Path
import unittest

from harness.r9.camera.compare import load, observe, projector, report


class Cameras(unittest.TestCase):
    def setUp(self):
        self.source = load()["source"]
        self.view = self.source["views"]["Primary"]

    def test_replay(self):
        observed = report()
        self.assertEqual(
            observed, json.loads(Path(__file__).with_name("evidence.json").read_bytes())
        )
        for name in ("relative", "embedded"):
            row = observed[name]
            self.assertEqual(row["changed"], ["clip", "world"])
            self.assertEqual(row["selection"], "MISSING_ACTIVE")
            self.assertEqual(row["camera"], "DRIFT")
            self.assertEqual(row["delivery"], "BLOCKED")
            self.assertEqual(row["projection"]["in_both_depth_ranges"], 56)
            self.assertGreater(row["projection"]["max_abs_axis_px"], 0)
            probes = row["boundary_probes"]
            for label in ("near", "far"):
                self.assertNotEqual(
                    probes[label]["source_in_depth"], probes[label]["import_in_depth"]
                )

    def test_positive_control(self):
        row = observe(self.source)
        self.assertEqual(row["camera"], "MATCHED_SUBSET")
        self.assertEqual(row["projection"]["max_abs_axis_px"], 0)
        self.assertEqual(row["selection"], "RETAINED")
        self.assertEqual(row["delivery"], "BLOCKED")

    def test_selection(self):
        for mutation in (
            {"active": None},
            {"active": "Other"},
            {"views": {}},
            {"views": {"Primary": self.view, "Other": self.view}},
            {},
        ):
            candidate = self.source | mutation if mutation else {}
            row = observe(candidate)
            self.assertEqual(row["delivery"], "BLOCKED")
            self.assertEqual(row["camera"], "INCONCLUSIVE")

    def test_projection_math(self):
        view = dict(
            world=[[1, 0, 0, 2], [0, 1, 0, 1], [0, 0, 1, 3], [0, 0, 0, 1]],
            sensor=[36, 24],
            lens=18,
            clip=[1, 2],
        )
        project = projector(view)
        self.assertEqual(project([2, 1, 2]), (144, 96))
        self.assertEqual(project([3, 2, 1]), (216, 24))
        self.assertIsNone(project([2, 1, 4]))
        self.assertIsNone(project([2, 1, 0]))

    def test_optics_pose_clipping(self):
        for key, value in [("sensor", [35, 24]), ("lens", 15), ("clip", [3, 10])]:
            self.source["views"]["Primary"] = self.view | {key: value}
            row = observe(self.source)
            self.assertEqual(row["changed"], [key])
            self.assertEqual(row["delivery"], "BLOCKED")
            if key == "clip":
                self.assertGreater(row["projection"]["depth_transitions"], 0)
            else:
                self.assertGreater(row["projection"]["max_abs_axis_px"], 0)
        self.source["views"]["Primary"] = self.view
        self.view["world"][0][3] += 1
        self.assertEqual(observe(self.source)["changed"], ["world"])

    def test_invalid(self):
        for key, value in [
            ("world", [[0] * 4] * 4),
            ("lens", float("nan")),
            ("lens", float("inf")),
            ("clip", [0, 10]),
            ("clip", [10, 3]),
            ("sensor", [24]),
            ("shift", 1),
        ]:
            self.source["views"]["Primary"] = self.view | {key: value}
            self.assertEqual(observe(self.source)["camera"], "INCONCLUSIVE")
        self.source["views"]["Primary"] = self.view
        self.view["world"][0][1] = False
        self.assertEqual(observe(self.source)["camera"], "INCONCLUSIVE")

    def test_stale_input(self):
        with self.assertRaises(ValueError):
            load(Path(__file__))
