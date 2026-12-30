from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest

from harness.r12.geometry import witness as w


class Boundary(unittest.TestCase):
    def setUp(self):
        self.cases = w.load("r10")["cases"]
        self.control = self.cases["control"]["source"]

    def test_all_recorded_witnesses(self):
        data = json.loads(Path(__file__).with_name("evidence.json").read_text())
        self.assertEqual(data, w.report())
        self.assertEqual(data["delivery"], "BLOCKED")
        for name, case in self.cases.items():
            for stage in ("imported", "staged"):
                for model in ("settings", "matrix"):
                    rows = data["witnesses"][name][stage][model]
                    self.assertEqual(set(rows), set(w.SIDES))
                    for side, row in rows.items():
                        point = [*map(Fraction, row["world_m"]), Fraction(1)]
                        for which, flag in (
                            ("source", "source_inside"),
                            (stage, "other_inside"),
                        ):
                            margins = w.camera(case[which], model)(point)
                            self.assertEqual(all(v > 0 for v in margins), row[flag])
                            self.assertTrue(
                                all(
                                    v > 0
                                    for i, v in enumerate(margins)
                                    if w.SIDES[i] != side
                                )
                            )
                        self.assertNotEqual(row["source_inside"], row["other_inside"])

    def test_equal_frustum_is_not_equal_raster(self):
        for model in ("settings", "matrix"):
            self.assertFalse(w.compare(self.control, self.control, model))
            # Scaling both axes leaves the frustum unchanged.
            self.assertFalse(
                w.compare(self.control, self.control | dict(percent=50), model)
            )

    def test_stale_projection(self):
        for mutation, sides in [
            (dict(shift=[0.125, 0.0]), {"left", "right"}),
            (dict(pixel_aspect=[1.0, 1.25]), {"bottom", "top"}),
            (dict(clip=[0.125, 8.0]), {"near", "far"}),
        ]:
            changed = self.control | mutation
            self.assertEqual(set(w.compare(self.control, changed, "settings")), sides)
            self.assertFalse(w.compare(self.control, changed, "matrix"))

    def test_stale_settings(self):
        changed = deepcopy(self.control)
        changed["projection"][1][2] = 0.25
        self.assertEqual(
            set(w.compare(self.control, changed, "matrix")), {"bottom", "top"}
        )
        self.assertFalse(w.compare(self.control, changed, "settings"))

    def test_crop(self):
        changed = self.control | dict(
            border=True, crop=True, region=[0.25, 0.25, 0.75, 0.75]
        )
        for model in ("settings", "matrix"):
            self.assertEqual(
                set(w.compare(self.control, changed, model)), set(w.SIDES[:4])
            )

    def test_bad_records(self):
        for mutation in [
            dict(shift=[False, 0.0]),
            dict(type="ORTHO"),
            dict(world=[[0.0] * 4] * 4),
            dict(clip=[1.0, 0.5]),
            dict(projection=[[0.0] * 4] * 4),
            dict(percent=True),
            dict(pixel_aspect=[1.0, 0.0]),
            dict(crop=True),
            dict(border=True, crop=True, region=[0.0, 0.5, 1.0, 0.5]),
        ]:
            with self.assertRaises(ValueError):
                w.camera(self.control | mutation, "matrix")
