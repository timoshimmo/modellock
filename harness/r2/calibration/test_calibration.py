"""Regression checks preserve adverse calibration observations."""

import json
from pathlib import Path
import unittest

from harness.r2.calibration import calibrate


class CalibrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = calibrate.run()

    def test_replay(self):
        self.assertEqual(
            self.data, json.loads(Path(__file__).with_name("evidence.json").read_text())
        )

    def test_coverage(self):
        runs = self.data["runs"]
        self.assertEqual(len({run["manifest"] for run in runs}), 6)
        self.assertEqual(len({run["profile"] for run in runs}), 2)
        for batch in runs:
            self.assertEqual(len(batch["rows"]), 10)
            for row in batch["rows"]:
                if row["expected"] == "CHANGED":
                    self.assertGreater(row["maxInputDeltaM"], 0)
                if row["case"] == "repeat":
                    self.assertEqual(row["maxInputDeltaM"], 0)
                    self.assertEqual(row["r1"], "SAME")
                if row["case"] == "incomplete-shell":
                    self.assertEqual(row["r1"], "BLOCKED")

    def test_measured_failures(self):
        scores = self.data["scores"]
        self.assertEqual(scores["r1"]["geometry"], dict(FP=12, TN=6, TP=12, blocked=6))
        self.assertEqual(
            scores["lab08"]["geometry"], dict(TP=6, FN=6, TN=18, blocked=6)
        )
        for version in ("lab08", "r1"):
            self.assertEqual(scores[version]["camera"], dict(TP=6, TN=12, FP=6))

    def test_same_observation_distinct_intent(self):
        for batch in self.data["runs"]:
            camera = {
                row["case"]: row
                for row in batch["rows"]
                if row["dimension"] == "camera"
            }
            self.assertEqual(
                camera["multiply"]["maxInputDeltaM"],
                camera["near-ulp"]["maxInputDeltaM"],
            )
            self.assertNotEqual(
                camera["multiply"]["expected"], camera["near-ulp"]["expected"]
            )
        self.assertEqual(
            43 * 0.001, calibrate.math.nextafter(43 / 1000, calibrate.math.inf)
        )
